#!/usr/bin/env python3
"""Say whether a GitHub repo is the signed-in user's alone. Read only.

Usage: solo_check.py [--me EMAIL ...] owner/repo [owner/repo ...]

Looks at the owner, fork status, collaborators, pending invitations, the author
of every pull request, and the author and co-authors of every commit on every
branch and pull request. Needs gh, signed in, and git.

Exit 0: every repo is SOLO. 3: at least one is NOT SOLO or OFF LIMITS.
1: something could not be read, which counts as not solo.

Emails are matched to GitHub accounts. One that matches nobody, such as
you@your-laptop.local, counts as someone else until you pass it with --me.

A repo whose owner/name contains a line of ~/.config/ark-skills/off-limits
(optional, one word per line, # for comments) is OFF LIMITS and is not read.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OFF_LIMITS = Path(os.environ.get("ARK_OFF_LIMITS", "~/.config/ark-skills/off-limits")).expanduser()
# Tools that commit on the owner's behalf. They are not people to ask.
TOOL_EMAILS = {"noreply@anthropic.com", "noreply@github.com"}


class Unreadable(Exception):
    pass


def run(*cmd):
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as err:
        raise Unreadable(f"{' '.join(cmd[:3])}: {err}") from err
    if done.returncode:
        raise Unreadable(f"{' '.join(cmd[:3])}: {done.stderr.strip()[:200]}")
    return done.stdout


def api(path, jq):
    """One JSON value per line of output, across every page."""
    return [json.loads(line) for line in run("gh", "api", "--paginate", path, "--jq", jq).splitlines()]


def is_tool(email="", login=""):
    return email in TOOL_EMAILS or login.endswith("[bot]") or email.endswith("[bot]@users.noreply.github.com")


def off_limits_word(repo, text):
    words = (line.split("#")[0].strip().lower() for line in text.splitlines())
    return next((w for w in words if w and w in repo.lower()), None)


def commit_people(log):
    """{email: (name, a commit they authored or None)} from the git log below."""
    people = {}
    for record in log.split("\x1e"):
        if not record.strip():
            continue
        sha, name, email, trailers = record.strip("\n").split("\x1f")
        email = email.strip().lower()
        if people.get(email, (None, None))[1] is None:
            people[email] = (name, sha)
        for line in trailers.splitlines():
            match = re.match(r"(.*?)\s*<([^>]*)>", line)
            other = (match[1], match[2].strip().lower()) if match else (line.strip(), line.strip().lower())
            if other[1]:
                people.setdefault(other[1], (other[0], None))
    return people


def judge(me, repo, my_emails, people, login_of):
    """Reasons the repo is not the user's alone. login_of maps a commit sha to a login."""
    why = []
    if repo["owner"].lower() != me.lower():
        why.append(f"owned by {repo['owner']}")
    if repo["fork"]:
        why.append("a fork of someone else's repo")
    why += [f"collaborator: {c}" for c in repo["collaborators"] if c.lower() != me.lower()]
    why += [f"pending invitation: {i}" for i in repo["invitations"]]
    why += [f"pull request by {a}" for a in sorted(set(repo["pr_authors"]))
            if a.lower() != me.lower() and not is_tool(login=a)]
    mine = {e.lower() for e in my_emails}
    for email, (name, sha) in sorted(people.items()):
        if email in mine or is_tool(email=email) or re.fullmatch(
                rf"(\d+\+)?{re.escape(me.lower())}@users\.noreply\.github\.com", email):
            continue
        login = login_of(sha) if sha else None
        if login and (login.lower() == me.lower() or is_tool(login=login)):
            continue
        account = f"account {login}" if login else "no GitHub account found"
        why.append(f"commits by {name} <{email}> ({account})")
    return why


def read_repo(name):
    # Reading collaborators needs push access; a 403 here ends as "could not read".
    base = api(f"repos/{name}", "{owner: .owner.login, fork: .fork, full: .full_name}")[0]
    full = base["full"]
    return {
        **base,
        "collaborators": api(f"repos/{full}/collaborators?per_page=100", ".[].login | tojson"),
        "invitations": api(f"repos/{full}/invitations?per_page=100", '.[] | (.invitee.login // .email // "someone") | tojson'),
        "pr_authors": api(f"repos/{full}/pulls?state=all&per_page=100", '.[] | (.user.login // "a deleted account") | tojson'),
    }


def read_people(full):
    # A mirror has every branch and pull request; tree:0 leaves the files out.
    with tempfile.TemporaryDirectory(prefix="solo-check-") as tmp:
        run("gh", "repo", "clone", full, f"{tmp}/r", "--", "--mirror", "--filter=tree:0", "--quiet")
        if not run("git", "-C", f"{tmp}/r", "for-each-ref", "--count=1").strip():
            return {}
        return commit_people(run("git", "-C", f"{tmp}/r", "log", "--all", "--no-show-signature",
                                 "--format=%H%x1f%an%x1f%ae%x1f%(trailers:key=Co-authored-by,valueonly)%x1e"))


def check(name, me, my_emails, listed):
    """(report, exit code) for one repo."""
    if off_limits_word(name, listed):
        return f"OFF LIMITS  {name}: on your own list, not read", 3
    try:
        repo = read_repo(name)
        # An old name can redirect to a repo that is on the list.
        if off_limits_word(repo["full"], listed):
            return f"OFF LIMITS  {name}: on your own list", 3
        why = judge(me, repo, my_emails, read_people(repo["full"]),
                    lambda sha: api(f"repos/{repo['full']}/commits/{sha}", "(.author.login // null) | tojson")[0])
    except Unreadable as err:
        return f"COULD NOT TELL  {name}: {err}. Treat it as not solo.", 1
    if why:
        return "\n".join([f"NOT SOLO  {repo['full']}", *(f"  - {w}" for w in why)]), 3
    return f"SOLO  {repo['full']}", 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repos", nargs="+", metavar="owner/repo")
    parser.add_argument("--me", action="append", default=[], metavar="EMAIL")
    args = parser.parse_args()
    listed = OFF_LIMITS.read_text() if OFF_LIMITS.exists() else ""
    try:
        me = json.loads(run("gh", "api", "user"))["login"]
    except Unreadable as err:
        sys.exit(f"COULD NOT TELL: {err}")
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda name: check(name, me, args.me, listed), args.repos))
    print("\n".join(report for report, _ in results))
    return max(code for _, code in results)


if __name__ == "__main__":
    sys.exit(main())
