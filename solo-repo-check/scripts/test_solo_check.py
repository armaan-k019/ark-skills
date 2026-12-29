"""Tests for solo_check.py. No network, no gh."""
import unittest

import solo_check as sc

REPO = {"owner": "sam", "fork": False, "collaborators": ["sam"], "invitations": [], "pr_authors": ["sam"]}


def log(*rows):
    return "\x1e\n".join("\x1f".join(row) for row in rows) + "\x1e\n"


def judge(people=None, login=None, me=(), **changes):
    return sc.judge("sam", {**REPO, **changes}, me, people or {}, lambda sha: login)


class Judge(unittest.TestCase):
    def test_alone(self):
        self.assertEqual(judge({"sam@x.org": ("Sam", "a1")}, login="Sam"), [])

    def test_each_kind_of_other_person_is_found(self):
        for changes in ({"owner": "acme"}, {"fork": True}, {"collaborators": ["sam", "kim"]},
                        {"invitations": ["kim"]}, {"pr_authors": ["sam", "kim"]}):
            self.assertEqual(len(judge(**changes)), 1, changes)
        self.assertEqual(len(judge({"kim@x.org": ("Kim", "a1")}, login="kim")), 1)

    def test_an_unmatched_email_is_someone_else_until_claimed(self):
        people = {"sam@laptop.local": ("Sam", "a1")}
        self.assertEqual(len(judge(people)), 1)
        self.assertEqual(judge(people, me=["Sam@laptop.local"]), [])

    def test_a_coauthor_without_commits_is_someone_else(self):
        self.assertEqual(len(judge({"kim@x.org": ("Kim", None)}, login="sam")), 1)

    def test_tools_and_own_noreply_address_are_fine(self):
        people = {e: ("x", "a1") for e in ("noreply@anthropic.com", "49+dependabot[bot]@users.noreply.github.com",
                                           "12+sam@users.noreply.github.com", "sam@users.noreply.github.com")}
        self.assertEqual(judge(people, pr_authors=["dependabot[bot]"]), [])

    def test_a_similar_noreply_address_is_not_mine(self):
        self.assertEqual(len(judge({"12+notsam@users.noreply.github.com": ("x", "a1")}, login="notsam")), 1)


class Parse(unittest.TestCase):
    def test_authors_and_coauthors(self):
        people = sc.commit_people(log(
            ("a1", "Sam", "Sam@X.org", "Kim <kim@x.org>\nClaude <noreply@anthropic.com>\n"),
            ("a2", "Kim", "kim@x.org", "")))
        self.assertEqual(people["sam@x.org"], ("Sam", "a1"))
        self.assertEqual(people["kim@x.org"], ("Kim", "a2"))
        self.assertIn("noreply@anthropic.com", people)

    def test_a_malformed_coauthor_is_kept(self):
        self.assertIn("kim", sc.commit_people(log(("a1", "Sam", "s@x.org", "Kim\n"))))

    def test_off_limits_words(self):
        self.assertEqual(sc.off_limits_word("me/Acme-site", "# work\nacme  # job\n"), "acme")
        self.assertIsNone(sc.off_limits_word("me/site", "\n# acme\n"))


if __name__ == "__main__":
    unittest.main()
