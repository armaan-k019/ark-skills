---
name: paper-submission
description: Take a finished paper through the mechanical steps of submitting it, covering the venue's format rules, blind-review anonymity (including hidden PDF details), the upload, replies to reviewers, the final version, and sharing code or data. Use when asked "is this ready to submit?", "check it's anonymous", "help me answer the reviewers", "prepare the camera-ready", or "release the code for this paper". To judge or improve the writing use scholar-evaluation or review-paper.
---

# Paper Submission

Good papers get sent back for a name in the PDF details or an eleventh page. None of that is about the research, and all of it can be checked.

Written in January 2027 to fill a gap. Not adapted from a third party.

## Hard rules

- He submits, signs forms, pays fees, and answers for the authors. Prepare everything up to that button.
- An unpublished paper is private. Keep its title, text, venue, and reviews out of public repos, PRs, search boxes, and online checkers.
- Check whether co-authors have agreed before changing their text or a shared folder.

## Step 1: The venue's rules, from its own page

Open this year's call and template. Write down, each with its link: deadline **with time zone**, page limit and whether references count, template version, blind or not, file type and size, required statements (ethics, data, AI use, funding), and whether a preprint is allowed. Do not fill a gap from last year. Mark it "ask the chairs".

## Step 2: Check the file that will be uploaded

Check the final PDF, not the source. For blind review, put every author, lab, school, city, grant number, project name, and site in a text file outside the repo, one per line:

```sh
uv run --with pypdf==6.17.0 <ark-skills>/paper-submission/scripts/pdf_check.py paper.pdf --max-pages 10 --terms <names file>
```

It looks in the text, document details, links, comments, bookmarks, and attachments, and for missing fonts. A hit in the reference list may be fine.

Then look at every page yourself:

- Names, logos, faces, or map labels inside figures. The script cannot see those.
- "Our earlier work [3]", thanks, footnotes, and code links that lead to a person. Use an anonymous copy of the code.
- Figures at printed size: smallest text readable, still clear in gray, every one mentioned in the text.
- "??", missing references, leftover notes, a table off the page.
- Supplementary files and their names get the same check.

Fix the source and export again. Then run it again, since a new export puts the author back.

## Step 3: Submit

Give him one list: the files, the title and abstract as plain text, keywords, author order, conflicts, and the answer to each form question. Aim a day early. After he submits, download what the site stored and run Step 2 on that.

## Step 4: Answer the reviewers

1. Split the reviews into numbered points, word for word. Mark each: wrong fact, missing evidence, unclear writing, or opinion.
2. Group by what would change the decision, and lead with that.
3. For each: the answer first, then the evidence, then where the paper changed. If they misread it, the text was unclear, so fix the text too.
4. New numbers come only from real logged runs (`experiment-discipline`). Never promise a result that does not exist. Agree where they are right.
5. Keep to the length limit and the blind rules, and stay polite to the rude one. Have `adversarial-review` read it as the harshest reviewer.

## Step 5: The final version

- Every promise made to reviewers is in the paper. Check them off one by one.
- Put back authors, affiliations, thanks, funding, and real links. Check name spelling and order with each author.
- Use the new template and page limit, which often differ. Run the script again without `--terms`.
- Permission for every figure that is not his. The copyright form is his to sign.

## Step 6: Share the code and data

- Start from a fresh clone on a clean machine or container, and follow only the README. Each main number should come out, within the spread reported.
- List which command makes which table or figure.
- Search the whole history for keys, private data, and personal paths. If any turn up, release a new repo without the history.
- Check that the data may be shared, especially anything about people. Otherwise say how to ask for it.
- Add a license he chose, a tagged version, and a permanent link (such as a DOI from Zenodo) in the paper.

## Report

```
Ready: yes | no     Deadline: <date, time, zone, and his local time>
Fixed: <...>
Needs him: <one list>
Not checked: <figures by eye, rules not found, ...>
```

## Tested

`uv run --with pypdf==6.17.0 paper-submission/scripts/test_pdf_check.py`: a name hidden in text, across a line break, and in the details, a link, and a comment, plus page limit, fonts, and attachments. It was also run on a PDF made by macOS. Steps 3 to 6 have not been used on a real submission.
