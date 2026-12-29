---
name: owner-steps
description: Handle the parts of a job only Armaan can do (API keys, sign-ins, DNS records, installs that need a password, approvals, payments) by doing everything else first, then giving one exact step at a time and checking each before the next. Use when one job in hand is blocked on a key, login, account, domain, or permission, and when he asks "tell me exactly what to do", "where do I put the key", "it got approved, now what", or "can you do it all?". For a list of everything waiting on him across a project, use project-status.
---

# Owner Steps

On 2026-12-07 a site had been down for two days because of one button. The instructions were correct, but they sat at the end of a long report. When they became three numbered clicks, Armaan did them, wrote "okay I refreshed both", and the site was live a minute later. The same pattern ran through the GPU pod setup: "where do I put the key?", "I have the key, tell me exactly what to do".

Written from the lab.armaankazi.com DNS thread and the TidePool pod thread of November and December 2026. Not adapted from a third party.

## Step 1: Make sure it is really his

Try it yourself first, with the access you have:

- Is the value already here? Look for the **name** in `.env.local`, `vercel env ls`, or `gh secret list`. Never print the value.
- Is there a command line tool that is already signed in (`gh`, `vercel`)?
- Can you reach the page in a browser you are allowed to use?

What stays his: signing in, creating keys and typing them in, paying, accepting terms, anything that needs his password or his phone, and any action a safety check refused to let an agent take. Do not route around such a refusal.

**Find the right place before sending him there.** The lab's DNS step cost a week because the domain's nameservers looked like Google Cloud, so a tool was installed and a sign-in opened for an account Armaan does not have. The records were in Squarespace. When you are not certain where something is managed, ask him that one question first.

## Step 2: Do everything else

Finish all that does not depend on his step, and prepare what comes right after it, so that his step is the last thing missing. Have the check for it ready before you ask.

Collect every step he will need, then order them: slow ones first (access requests, DNS), then those that unblock the most. Tell him how many there are.

## Step 3: Give one step

```
Step 1 of 3: make an OpenAI key.
1. Open https://platform.openai.com/api-keys
2. Click "Create new secret key", name it tidepool, click Create.
3. In Terminal on your Mac, paste this and press Return, then paste the key when it asks:
   <command>
You'll see: "saved".
Tell me when it's done and I'll check it.
```

- One step per message, with one outcome. Three or four clicks at most.
- The direct link, and the button's words as they appear on the page. If you have not seen the page, say that the wording may differ.
- Say which machine and which window: "Terminal on your Mac", "the RunPod web terminal". He sometimes writes from a different computer, and a command pasted into the wrong terminal looks like a broken command.
- Say what success looks like.
- Give values to copy in a code block, alone: record type, name, and value on separate lines.
- No background and no alternatives unless he asks.

### Keys

He never sends a key in chat, and you never ask for it there. Give a command that reads it without showing it and writes it where it belongs:

```sh
cd ~/dev/<project> && printf 'Paste the key, then press Return: ' && read -rs K && echo && \
  printf '\nOPENAI_API_KEY=%s\n' "$K" >> .env.local && unset K && echo saved
```

If the variable is already in the file, replace that line instead of adding a second. For Vercel, have him run `vercel env add <NAME> production` in a linked folder and paste it at the prompt. If a key does end up in chat, a log, or git, tell him to revoke it and make a new one.

## Step 4: Check it, then go on

Check each step yourself. "Done" from him means "please look".

| Step | Check |
|---|---|
| Key saved | The name is in the file, then one cheap real call succeeds. Report the status, not the key. |
| DNS record | `dig +short <name>`, then ask the domain's own nameserver too. |
| Site on a new domain | `curl` over `https`. DNS can be right while the certificate is missing. |
| Install | The tool's `--version` in a new shell. |
| Access request | Load the thing that was locked. |

- If it worked: one line, then the next step.
- If not: ask for a screenshot or read the error, say what it means in one sentence, and give one corrected step. Do not repeat the same instructions.
- If it needs time (DNS, approvals), say roughly how long, do something else, and check again yourself. Do not make him the timer.

When the last one passes, finish the job that was waiting on it, and undo anything installed along the way that turned out not to be needed.

## Checklist

- Everything that did not need him was finished first.
- The place was confirmed before he was sent there.
- One step per message, with the link, the exact words, and what he will see.
- No key was shown, asked for in chat, or logged.
- Each step was checked before the next.
- The original job was finished.
