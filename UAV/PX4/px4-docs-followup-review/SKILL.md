---
name: px4-docs-followup-review
description: Follow-up review of a PX4-Autopilot docs or board PR after an earlier (often AI-assisted) review round. Resolves review threads the author has fixed, pushes a commit with the unambiguously correct fixes (typos, formatting, changes the author has confirmed but not made), then posts one grouped review with inline comments and suggestions plus a summary listing the commit, non-line questions and still-outstanding threads. When everything is addressed (or only very trivial items remain) it posts nothing and tells the user the PR is ready to approve. Use when the user asks for a follow-up, follow-on or re-review of a PX4 PR, or to "resolve fixed threads and post a review", or invokes /px4-docs-followup-review with a PR number.
---

# PX4 docs follow-up review

A follow-up round on a PR that has already had at least one review.
The user has authorized these writes for this workflow: pushing one commit to the PR branch, resolving review threads, and posting one review.
The review is posted only when the PR still needs the author (see step 5). Otherwise the user approves it themselves.
This overrides the read-only rule in `px4-board-doc-review`, `px4-gnss-doc-review`, `px4-rangefinder-doc-review`, `px4-power-module-doc-review` and `px4-doc-review`. Use those skills' references as checklists, but do the writes described here.

Argument: a PR number or URL (bare number means `PX4/PX4-Autopilot`). With no argument, use the PR for the current branch (`gh pr view`).

## 1. Gather

- `gh pr view <n> --json number,title,url,headRefName,headRepositoryOwner,maintainerCanModify,state,files`.
  Stop if the PR is closed or merged. If `maintainerCanModify` is false, skip the commit step and put the fixes in the review as suggestions instead; say so to the user.
- Fetch all reviews, PR comments, and review threads (with `id`, `isResolved`, `resolvedBy { login }`, `isOutdated`, `path`, `line`, `originalLine`, and each comment's `databaseId`, author, createdAt, body) in one GraphQL query. Save it to the scratchpad; it's large.
- Find the last review by the user. Its body lists what was asked and what was still open: that's the baseline.
- Build the list of threads to check (step 2), and print every comment of each one in full:
  - every thread opened in the last review, resolved or not
  - every thread that was still unresolved when the last review was posted, or was listed in its "still open" section
  - every other thread resolved since the last review, by anyone other than the user

  Leave out only threads the user resolved (`resolvedBy` is the user's login): the user has accepted those.
  Don't filter threads out by `isResolved` or by date alone.
- Diff the branch from the commit that review covered to the PR head (`git fetch <fork-url> <branch>` first, and make sure the local branch matches the PR head). Exclude binaries from the text diff, but list them.

## 2. Assess each thread from step 1

For every thread on the step 1 list, and every item in the last review's "still open" list, decide from the diff, the current page and the author's replies:

- **Fixed**: resolve it.
- **Fixed except a mechanical remainder**: make the remainder in the commit, then resolve it.
- **Partly answered**: leave it open, and say what's still missing in the outstanding list.
- **Unanswered**: leave it open and list it as outstanding.

A thread the author resolved still needs checking: resolving it isn't the same as addressing it.
Accept it only if every question and suggestion in it was addressed, either by a change on the current page (check the page, not only the diff) or by a reply in the thread.
A reply that answers one question in a comment that asks two leaves the other open.
If something was missed, don't reopen the thread: list it under "Still open from earlier reviews", say it was resolved, and say what's still missing.
In the report to the user (step 6), list each thread the author resolved with your verdict.

Check the author's new changes for regressions and new issues too:
- the board files (`boards/<vendor>/<board>/`), for dead code or leftovers the change exposed
- images: render SVGs (a scratchpad venv with `cairosvg`) and look at them, and check whether new assets are actually referenced.
  For every new or changed raster image (`.jpg`, `.png`), first look at it for excess whitespace or empty background around the subject.
  To measure it, take the bounding box of the pixels that differ from the corner colour (PIL `ImageChops.difference` + `getbbox`).
  It needs cropping if the margins are large, for example if the subject spans less than about two thirds of the image's width or height.
  - **Needs cropping:** don't convert, compress or commit any change to it.
    Put an inline comment on the line where the page uses the image, asking the author to crop it to the subject and then run `yarn filecheck <file> --to-webp` on a photo, or `--save-compression` on a screenshot.
  - **A photo (`.jpg`, or a `.png` photo) that needs no cropping:** convert it to WebP with the docs filecheck tool: `cd /home/ubunut/github/PX4/filereduce && yarn filecheck <absolute-path> --to-webp`.
    It writes `<name>.webp` and removes the original, and skips the conversion when the WebP would be no smaller.
    Update every reference to the old name in `docs/en`.
    If the original is already on `main`, restore it (`git checkout HEAD -- <file>`), because translated pages still reference it.
  - **Anything else** (a screenshot, or a photo that wasn't converted): compress it with `yarn filecheck <absolute-path> --save-compression`.

  Look at the image again after it's written. The converted or compressed file and the updated references go in the commit (step 3). If the tool skipped the image, there's nothing to do.
- CI status (`gh api repos/PX4/PX4-Autopilot/commits/<sha>/check-runs`)
- facts the author supplied, checked against their own sources (drawings, board files) where possible

For board, GNSS, rangefinder or power module pages, use the matching specialist skill's references (page template, board-sources worksheet) for the checks. A follow-up round is scoped to what changed and what's still open; it isn't a full new review.
One check runs every round regardless: on a board page whose badge is `main (PX4 vX.Y)`, the Building Firmware tip must carry the version (T-F1 in the board page template: "Most users will not need to build this firmware (from PX4 vX.Y)."). The version is the badge's, so fixing it is an unambiguous fix for the commit.

## 3. Commit the unambiguous fixes

Make only changes that are clearly correct and need no input from the author:
- typos, formatting, quote and backtick style, one sentence per line
- battery cell counts in upper case (`6S`, `2-6S`, never `6s`), every case on the page, without asking
- WebP conversion or compression of new or changed images that don't need cropping (from the filecheck run in step 2), without asking
- changes the author confirmed in a thread but didn't make
- edits that bring the page in line with the board source, where the fact itself is settled

Unit spacing needs the user's go-ahead first: PX4 prefers no space between a value and its unit symbol (`3V`, not `3 V`), and dimensions give the unit once, at the end (`36 x 42 x 8.63mm`).
Ask the user once whether to fix every case on the page, listing the lines, and make it one change in the commit.

Anything that's a content decision (adding images, removing a claim, a firmware change) goes in the review as a suggestion.
Docs-only changes are preferred. Leave firmware changes as suggestions unless the user says otherwise.

Then:
- run Prettier on the changed markdown (`cd docs && npx --no-install prettier --check <files>`)
- commit with the `/commit` skill: `docs(boards): ...` or a fitting scope, with the `Assisted-by:` trailer and no `Co-Authored-By`. Stage only the intended files, never submodule changes.
- push to the contributor's fork: `git push https://github.com/<owner>/<repo>.git HEAD:<headRefName>`

## 4. Resolve the fixed threads

Use `resolveReviewThread` (GraphQL) for each thread judged fixed in step 2, after the commit is pushed.

## 5. Post one grouped review, unless the PR is ready to approve

First decide whether the PR is ready to approve.
It is ready when, after the commit, the outstanding list is empty, or holds only very trivial items, and CI is green.
A very trivial item is one the PR can merge without: an optional suggestion the author declined or ignored, or a small wording or style preference.
These are never trivial: a fact the author still has to confirm, a missing or wrong section, an image that needs cropping, a broken link, and failing CI.

**Ready to approve:** don't post a review, and don't reply in any thread.
Do the commit (step 3) and resolve the fixed threads (step 4) as usual, then go to step 6 and tell the user it's ready to approve.
The user approves it themselves.

**Otherwise**, post the review as below.

Post with `gh api repos/PX4/PX4-Autopilot/pulls/<n>/reviews --input <json>`, using `event: "COMMENT"` and `commit_id` set to the full SHA of the new head.

**Inline comments**, one per issue, each on the line it's about:
- Before posting, print each anchor line with `sed -n <line>p` and check it's the intended line. Never anchor on a blank line.
- Use `suggestion` blocks wherever the fix is concrete. An empty suggestion block deletes the line(s). Use `start_line`/`line` for multi-line ranges.
- Use `side: "RIGHT"` on lines in the head version.
- Keep comments terse: say what's wrong, give the evidence (`file:line`, a commit SHA), and ask one clear question. No contrast clauses ("X, not Y"): state the fact.

**Review body**, in this order:
1. A note that this is an AI review: `> [!NOTE]` / `> This is an AI review (Claude).`
   Put the hidden marker `<!-- ai-review skill=px4-docs-followup-review round=followup -->` on the line before the note. GitHub doesn't show it; the reviewer's triage report uses it to find AI review rounds.
2. "I've resolved the N threads that are now fixed, and pushed `<short-sha>` to your branch with these changes:", then a bullet per change with a bold label. Then: "Please pull before making further changes, and check that the changes in `<short-sha>` are correct for your hardware."
3. **New since the last review**: a one-line pointer to the inline comments, then any questions that can't go on a specific line (CI state, files the PR doesn't change, cross-file questions).
4. **Still open from earlier reviews**: one bullet per outstanding thread, linked as `https://github.com/PX4/PX4-Autopilot/pull/<n>#discussion_r<first-comment-databaseId>`, with what's still missing when it was partly answered.

Don't reply inside existing threads. A follow-up on an open thread goes in the "still open" bullet.

## 6. Report to the user

**Ready to approve:** start with "Ready to approve" and one line on why, then:
- the commit SHA and a line for each change, if there was a commit. The author hasn't been told about it, so the user may want to mention it when approving.
- the threads resolved
- the threads the author resolved, each with whether the change or reply addressed it
- the very trivial items left, if any, each in one line, with why they don't block the merge
- anything you couldn't verify

**Review posted:** give the review link, then:
- the commit SHA, and a line for each change
- the threads resolved
- the threads the author resolved, each with whether the change or reply addressed it
- each inline comment, in one line
- the outstanding list
- anything you couldn't verify (blocked URLs, unrendered assets), and any mistake made while posting

Keep it short. The user will read the PR itself.
