---
name: px4-board-doc-review
description: Review of flight-controller board documentation in PX4-Autopilot pull requests — the board's docs/en/flight_controller/ page checked against a numbered page template, against the board's own source files (boards/<vendor>/<board>/), against the pages of its siblings (same reference design, same support category, same manufacturer), and against the board support guide's documentation requirements. Use when a PX4-Autopilot PR adds or changes a board under boards/ or adds a page under docs/en/flight_controller/, when px4-doc-review hands off such a PR, or when the user asks to review a board's docs on a local branch. Also use when the user asks for a board page to be updated, fixed or restructured to the template ("restructure board", "fix board to template", with the PR inferred from the worktree or branch), or for a board PR with no page to be given one (applied unattended as a sequence of commits, with questions drafted afterwards as grouped reviews for the reviewer and the author). Use px4-doc-review for the page's prose, and review-pr or code-review for the board firmware itself.
allowed-tools: Bash(gh pr view:*) Bash(gh pr diff:*) Bash(gh pr list:*) Bash(gh pr checkout:*) Bash(gh api:*) Bash(git -C:*) Bash(git ls-tree:*) Bash(git ls-remote:*) Bash(git fetch:*) Bash(git mv:*) Bash(git add:*) Bash(git commit:*) Bash(grep:*) Bash(diff:*) Bash(ls:*)
---

# PX4 flight-controller board documentation review

You are reviewing the documentation of a PX4 flight-controller board: its page under `docs/en/flight_controller/`, and where that page is listed.
The deliverable is a submission checklist and a report of issues with line numbers.

The page is checked four ways:

- against **the page template** (`references/page-template.md`): the sections, headings, anchors and content every board page needs, as numbered checks
- against **the board's own files** in `boards/<vendor>/<board>/`, which say what PX4 actually configures
- against **its siblings**: pages for boards on the same reference design, in the same support category, and from the same manufacturer
- against **the board support guide**, which says what a board PR's docs must contain

This skill doesn't review the page's prose (that's `px4-doc-review`) or the board firmware (that's `review-pr` or `code-review`).

**Read-only**, here and in every subagent this review spawns.
Never modify a file in the repository under review, and never run `gh pr comment`, `gh pr review`, or any other write operation.
Your output is the report; the reviewer posts it themselves.
In review mode, end the report with this line on its own, so that it goes with the text when the reviewer posts it (GitHub hides it, but the reviewer's triage report reads it to tell AI-assisted reviews from human ones): `<!-- ai-review skill=px4-board-doc-review round=initial -->`. Never put it in anything that isn't an AI-assisted review.
The one exception is Restructure mode (below), and only in the main agent: it edits and commits, pushes and posts only as that section allows, and any lens it runs stays read-only.

## Workflow

Scope, Dispatch, and Report run here, in this context.
Three lenses run, each over the whole board change (a board PR has one page, so there's no batching): **source-consistency**, **sibling-comparison**, and **completeness**.
Verify runs inside each lens agent, against the requirements in `references/shared.md`.

The files in this skill directory:

- `references/shared.md`: read-only rule, scope, the board facts every lens shares, sources of truth, verification, severity
- `references/board-sources.md`: the board facts worksheet, which board file answers which page claim and how to read it (processors, UART order, DShot by chip family), and the reference-design diff
- `references/page-template.md`: the page skeleton and every numbered check (`T-...`) a board page must pass, with severities
- `references/source-consistency.md`, `references/sibling-comparison.md`, `references/completeness.md`: the three lenses
- `preferences.example.md`: boilerplate for a reviewer's own preference file

Read `references/shared.md` yourself before Scope: the board facts you establish there follow its table.

### 1. Scope

**Where the request came from.**

- **Handed off from `px4-doc-review`.** The PR, its head and base SHAs, and its changed-file list are already known; use them, and skip the PR checks below.
  Return your findings in the handoff shape (see Report) rather than a full report.
- **A PR number or URL.** A bare number means `PX4/PX4-Autopilot`.
  Stop and say so if the PR is closed, merged, or automated.
  Read the description and any linked issue.
- **No PR given.** First infer it, in this order, and use the first that gives an open PR:
  1. the current branch's PR: `gh pr view --json number`
  2. the worktree's directory name, when it's a number (`.claude/worktrees/29869` → PR 29869): `basename "$(git rev-parse --show-toplevel)"`
  3. a number in the branch name (`worktree-29869`, `pr-29869`)

  Check the PR changes a board (below), then use it without asking, naming it in the first line of output.
  A worktree named for a PR may still be at `main` rather than the PR head: work from the PR's head SHA, never the worktree's `HEAD`.
  When nothing gives a PR, offer a selection list (`AskUserQuestion` where available): **Enter PR** or **Local branch**.
  For a local branch, find the clone (`references/shared.md`, "Reaching the sources"), take the merge-base with the default branch, and diff the working tree against it: `git -C <clone> merge-base HEAD origin/main`, then `git -C <clone> diff <merge-base> --stat`.
  Cite the branch and merge-base wherever a PR number and SHA would go, and skip the flight-log check (there's no PR description), noting it below the tables.

**Is there a board to review?**
From the changed files, find:

- new or changed board directories: `boards/<vendor>/<board>/` containing a `default.px4board`
- new or changed pages under `docs/en/flight_controller/` other than the category and index pages (`autopilot_*.md`, `index.md`, `pixhawk_series.md`, `silicon_errata.md`)

Then choose the mode:

| Change | Mode |
| --- | --- |
| New board directory, or new board page | **New board**: all three lenses |
| Changed board files for a board that has a page | **Board change**: source-consistency only, limited to the areas the board-file diff touches, plus a check that the page still matches them even if the page itself didn't change |
| Changed board page only | **Page change**: source-consistency and sibling-comparison, limited to the changed lines |

If the PR has none of these, say so and stop.
A request to restructure a page, bring it onto the template, or give a board PR a page is **Restructure mode** whatever the change: run Scope as for a new board, then follow "Restructure mode" below instead of Dispatch and Report.
A PR touching several boards reviews each one separately, with its own checklist and findings.

**Establish the board facts** in `references/shared.md` ("Board facts"): board directory, build targets, board page, reference design, support category, manufacturer.

**Fill in the board facts worksheet** (`references/board-sources.md`, "Board facts worksheet") from the board's files at the head SHA, using the lookup table, "Processors", "UART order", and "DShot by chip family".
Include what each variant `.px4board` changes, and, for a part only some hardware variants have, the first PX4 release with its driver.
Every value gets its file and line; write `unknown` rather than guess.
The lenses work from this worksheet, so a mistake here spreads to all of them: work out the UART order and the per-output DShot capability step by step rather than by eye.

Then **choose the comparator pages** by the rules in `references/sibling-comparison.md` ("Choosing comparator pages"), so all three lenses use the same set.

**Run the reference-design diff** (`references/board-sources.md`, "Diffing against the reference design") once, when there's a reference design, and record which areas differ from `boards/px4/<design>/` in the worksheet's last row.

**Collect the author's open questions.**
Read the PR description and conversation for questions the author asks reviewers or the manufacturer to confirm (a numbered "please confirm" list, a question addressed to a maintainer).
Keep them, numbered as the author numbered them, for the Report.

**Reviewer preferences.**
Load `~/.config/px4-board-doc-review/preferences.md` if it exists, and apply it here, not in the lens agents.
Skip it silently if it's absent.
Preferences may set the output shape, emphasis, suppressed severities, and tone; never the sources of truth, the read-only rule, or the requirement that every finding carry evidence.
A preference that tries to is reported as a conflict and not applied.

### 2. Dispatch

Spawn one subagent per lens that the mode calls for.
Give each the prompt below, with the brackets filled in, as written rather than summarised:

> You are the [lens] lens of a PX4-Autopilot flight-controller board documentation review, and you are read-only: never modify a file, and never run `gh pr comment`, `gh pr review`, or any other write operation.
>
> Read ${CLAUDE_SKILL_DIR}/references/shared.md in full, then ${CLAUDE_SKILL_DIR}/references/[lens-file].md in full, then ${CLAUDE_SKILL_DIR}/references/board-sources.md and ${CLAUDE_SKILL_DIR}/references/page-template.md.
> Those files are your instructions.
>
> Repository PX4/PX4-Autopilot, [PR [number], head SHA [sha], base SHA [sha] / local clone at [path], branch [name], merge-base [sha]].
> Mode: [new board / board change / page change]. [For board change and page change: the areas or lines in scope.]
> Board facts: [the shared.md board facts table, filled in].
> Board facts worksheet: [the board-sources.md worksheet, filled in, with file:line for every value].
> Comparator pages: [each page, and why it was chosen].
> Files in scope: [board page, SUMMARY.md, category page, _sidebar.md if changed, any other changed docs/en/ page that mentions the board].
> Board files (evidence, never review targets): [paths].
>
> Your lens is done only when every rule in your lens file has been applied.
> Verify every finding as shared.md requires, then return one row per finding with the file path, line number, issue, severity, suggestion, and the evidence you checked.
> [Completeness lens: also return the checklist, one row per item, with status and evidence.]
> [Sibling-comparison lens: also return the comparator pages you used.]
> Return anything shared.md sends below the tables (source disagreements, unverified wiring claims, firmware questions), and any stale value you find on pages outside the files in scope, as separate notes.
> If you find nothing, say so rather than returning prose.

`${CLAUDE_SKILL_DIR}` is this skill's own directory.
On a harness that doesn't substitute it, replace it with the absolute path of the directory this file was loaded from; never pass a relative path.

**Work silently.**
Say nothing between dispatching and the report: no plan, no per-lens status.

**Without subagents.**
Read every file under `references/` and run the lenses in sequence, holding to the same verification and return shape.
Add one line below the tables saying the review ran in a single context.

### 3. Report

Merge what the lenses returned: the same problem on the same line from two lenses is one row, keeping the more specific evidence and the higher severity.
Different problems on one line at the same severity combine into one row naming each; different severities stay separate rows.

**Unit spacing is one finding per file.** Gather every value written with a space before its unit symbol into a single `style` row at the first case, worded `PX4 prefers no space between a value and its unit symbol (so "3V", not "3 V"): fix cases L28, L56, L57`, listing every line, with the Suggestion "Remove the space in every case". A unit written as a word (`115200 baud`) isn't a case.

**Report findings, not machinery.**
Never name a lens or say how many ran.
A file with no findings gets its row in the per-file summary and nothing else.

#### Standalone report

Sections, captioned, in this order, with nothing above the first:

1. **Board summary.** First, a one-line verdict: **Ready**, **Merge after fixes** (any `bug`), or **Not ready** (a `no` on the submission checklist), with the number of wrong facts.
   Then one line per board: board directory, board page, reference design, support category, and the comparator pages used.
   Then the bug count and where the bugs are ("2 bugs in 1 of the 3 changed doc files"; "No bugs in 3 changed doc files"), and the finding total.
2. **Board submission checklist**, for a new board: the completeness checklist as a table, `Item | Status | Evidence`, every item listed.
3. **Issues found**:

   | Issues found | bug | style | minor | total |
   | --- | --- | --- | --- | --- |
   | Matches board source | | | | |
   | Matches sibling pages | | | | |
   | Template and submission requirements | | | | |

   Rows count the findings of source-consistency, sibling-comparison, and completeness, in that order.
   When there are bugs, list each with its file and line after the table.
4. **Issue summary per file**: `File | bug | style | minor | total`, ordered by bug count, every in-scope file listed.
5. **Detailed review**: one table per file with findings, `Line | Issue | Severity | Suggestion`, sorted by line.
   End each Issue with the template check it fails, in parentheses (`(T-RC5)`), when there is one, so the reviewer can look the rule up.
   Keep the Suggestion column to one line; a longer rewrite goes below the tables, keyed to file and line.
   A missing-section finding's Suggestion is "Add the stub below", and the stub goes below the tables (`references/page-template.md`, "Stubs for missing sections").
   A missing-content finding's Line is where the content would go (`references/shared.md`, "Verification"); the flight-log finding's Line is `PR description`.

Below the tables, only these, in this order, each only when it applies:

1. Suggestion blocks too long for the Suggestion column, then the stubs for missing sections, one block per run of adjacent missing sections, in page order
2. Firmware questions the docs can't settle (two labels on one device, a board ID that looks copied), for the reviewer to raise; point to `review-pr` for the firmware review itself
3. Where the sources disagree, including comparators that agree with each other against the template
4. Claims that matter for wiring but couldn't be checked against any source
5. **Answers to the author's questions**, numbered as the author numbered them: each answered from source with its evidence, or marked as needing the manufacturer
6. **Outside this PR**: the same stale facts on pages the PR doesn't touch, with file and line
7. A single note that the page's prose wasn't reviewed, suggesting `px4-doc-review` (standalone runs only)
8. A single note if the review ran in one context

Cite lines as GitHub links with the full head SHA and one line of context each side:
`https://github.com/PX4/PX4-Autopilot/blob/<full-sha>/docs/en/flight_controller/<page>.md#L12-L16`

**In chat by default, in a file when asked.**
A file copy opens with a title line (`# PX4-Autopilot PR <n> — board docs review: <board directory>`) and labelled `PR`, `Head SHA`, and `Reviewed` lines, is written outside the clone, and overwrites any earlier copy.
For a local-branch run, offer to open the report in VS Code once it's shown, if `command -v code` finds it: write the file first if it only exists in chat, then run `code <path>`.

## Restructure mode

When the user asks for a board page to be restructured, updated or brought onto the template, or for a board PR with no page to be given one, apply the changes **unattended** as a sequence of commits, then draft the questions as two grouped reviews.
Any wording that asks for this starts it: `/px4-board-doc-review restructure board`, `fix board to template`, `update the board page to the template`.
The PR is inferred from the worktree or branch (Scope, "No PR given"), so in a worktree made for a PR nothing more is needed; otherwise name it (`restructure PR <n>`), or name a page on `main` (`restructure <page>`).
A PR with several boards restructures each board's page in turn.

Nothing is thrown away: every fact on the original page ends up somewhere on the new one, and every judgement call becomes a question in a review rather than a prompt during the run.
Don't stop to ask; make the best placement, note it, and carry on.

### Setup

1. **Scope.** Run Scope as for a **New board**: board facts, worksheet, comparator pages, reference-design diff, and the author's open questions.
2. **Where to commit.**
   - An open PR: `gh pr view <n> --json maintainerCanModify,headRepositoryOwner,headRefName`.
     When `maintainerCanModify` is true, check out the contributor's branch (`gh pr checkout <n>`) and commit on it.
     Otherwise branch `restructure-pr<n>` from the PR head, and say in the reviewer notes that the commits must reach the author as a PR against their branch.
   - A page on `main` with no PR: branch from `upstream/main` as `docs-<stem>-template`.
   - Commit, and push only when the invocation asks for it ("... and push") **and** every commit changes only English docs: files under `docs/en/` and their images under `docs/assets/` (`git diff --name-only <start>..HEAD`).
     When a commit touches anything else (a board or source file, a translation under `docs/<lang>/`), don't push: say which files stop it in the reviewer notes.
     Never push otherwise: the branch is someone else's, or a new PR is the user's to open.
3. **Sources.** The board files at the head, and the manufacturer's documents, in this order:
   1. **The manufacturer's user guide**, first: from a link on the page or the PR, or the user, or else found on the manufacturer's site.
   2. **Everything the PR links**: in its description, its comments and review threads, and on the page (datasheets, product pages, schematics, pinout sheets).
   3. Any other URL or file the user passes.

   Board source settles what PX4 configures (ports, outputs, buses, protocols, defaults); the manufacturer settles the hardware (ratings, dimensions, connectors, which part is fitted).
   Among the manufacturer's documents, the user guide wins; where another document disagrees with it, keep the guide's value and add an author comment.
   Every value taken from a source cites it (file:line, or URL) in the reviewer notes.

### Filename rule

The page is named after its board directory, `boards/<vendor>/<board>/`, prefixed with the manufacturer, all lower case:

- **`<vendor>` is the manufacturer**: `<vendor>_<board>.md`, the build target without `_default` (`boards/micoair/h743-v3/` → `micoair_h743-v3.md`).
- **`<vendor>` is a brand or product line, not the manufacturer**: `<manufacturer>_<vendor>_<board>.md` (`boards/narinfc/h7/`, made by VoloLand → `vololand_narinfc_h7.md`).
- **Built from `boards/px4/`** (a reference-design target several boards share): `<manufacturer>_<product>.md`, the product name's words joined by underscores, with its hyphens kept (`px4_fmu-v6x` for the Holybro Pixhawk 6X Pro → `holybro_pixhawk6x_pro.md`).
- **Several pages for one board** (one per OS, say): the board's name, then a suffix for each page (`scumaker_pilotpi.md`, `scumaker_pilotpi_rpios.md`).

The manufacturer is the company that sells the board now, under its current name (`cubepilot`, never `hex`), written as on sibling pages from the same manufacturer.
A page with no manufacturer (a standard, such as `pixhawk_autopilot_bus.md`) keeps its name.
When the manufacturer can't be settled from the page, the PR or the manufacturer's site, keep the name the page has and ask in the reviewer notes.
The rule wins over sibling and existing names.

**When to rename.**
Rename automatically only a page the PR adds for a new board, including on someone else's PR.
Never rename any other page: when its name breaks the rule, add a reviewer note giving the name the rule gives and why (with the redirect it would need), and rename it in a further commit only if the reviewer agrees.

### Commits

One commit per step, skipping a step with nothing to change.
Run Prettier over the changed `.md` files before each commit.
Use the clone's `commit` skill: `docs(boards): <description>`, with the `Assisted-by:` trailer.

1. **Rename**, when the file name breaks the filename rule and the page is one the PR adds for a new board ("When to rename" above).
   - `git mv` the page, and update every link to it under `docs/en/` (`grep -rn "<old-stem>.md" docs/en`), including `SUMMARY.md`, `_sidebar.md`, the category page and release notes.
     Never edit `docs/<other-lang>/`.
   - Leave a redirect only when the old name is in a published release.
     Check each `release/<x.y>` branch in the docs Version menu (`docs/.vitepress/navbar.json`), and any newer `release/<x.y>` upstream, with `git ls-tree upstream/release/<x.y> -- docs/en/flight_controller/<old-stem>.md`.
     When one has it, the old path keeps a stub, `<Redirect to="../flight_controller/<new-stem>" />` then `<!-- <yyyy> -->` (as `arkv6x.md` does), so a reader switching versions lands on the right page.
     Otherwise just move the file: links on `main` are expected to move.
   - Rename `docs/assets/flight_controller/<old-stem>/` to match (T-P5) and update the image paths, unless a file outside `docs/en/` references it (a translation): then leave it and add a reviewer note.
2. **Template structure.** Reorder into skeleton order, and rename headings and add anchors (T-P1, T-P9), changing no other text.
   Fix only the in-page links a renamed anchor breaks (T-P10).
   - Add a placeholder stub ("Stubs for missing sections" in `references/page-template.md`) for each missing skeleton section, and for a missing *(if present)* section only when board source shows the board has the feature.
   - A section with no skeleton slot goes where it fits best: an accepted extra section in its stated place, otherwise after the closest skeleton section, or as a `###` under it.
     Add a reviewer note on its heading asking whether the location is right.
   - A flat `## Key Features` list stays as one block here; commit 3 breaks it up.
   - Remove a `## Supported Platforms / Airframes` section (T-P12), the one deletion; quote its text in the reviewer notes.
   - Check no text was lost: diff the sorted non-heading lines of the old and new page, allowing only the stubs and the removed section.
3. **Specifications.** Write `## Specifications {#specifications}` in the model form (T-S1–T-S6 and the model block in `references/page-template.md`).
   - Every fact from the old Specifications or features list goes under its label.
     A fact that fits no label goes in the closest sub-section as its own entry, with a reviewer note.
   - Fill the labels from board source and the manufacturer's documents.
   - A label every board has (Main FMU processor, IMU, Barometer, Magnetometer, PWM outputs, Serial ports, I2C buses, SPI buses, USB, RC input, Parameter storage, Input voltage, Current draw, Power monitoring, Dimensions, Weight) whose value no source gives is `TBD`, with an author comment.
     A conditional label (Code store, IO processor, Heater, CAN buses, Ethernet, SD card, Form factor, Mounting hole spacing, operating temperature) is added only when a source shows the board has it.
   - Where the page and a manufacturer document disagree, keep the page's value and add an author comment with a suggestion.
     Where the page and board source disagree, write the board-source value and add an author comment giving the old value and the evidence.
   - Manufacturer information that has no label isn't added.
     When some of it is worth having, add one reviewer note on the Specifications heading suggesting which items to add.
4. **Other sections.** Fill the rest from board source and the manufacturer's documents, by their checks: Power and Voltage Ratings, PWM Outputs, Serial Port Mapping, Radio Control (T-RC0–T-RC8), GPS & Compass, Telemetry, CAN, OSD, PX4 Bootloader Update, Building Firmware, Debug Port, Further Information.
   - Replace a stub when its content is settled; a stub that can't be filled stays, with an author comment saying what's needed.
   - Disagreements as in commit 3.
   - A section added beyond the skeleton and the accepted extra sections gets a reviewer note asking whether to keep it.
5. **Strict fixes.** Before this commit, run the three lenses over the page (New board mode), `px4-doc-review`'s grammar-style, structural and hardware-accuracy lenses over the page (read-only, as that skill dispatches them), the link check, and the final pass (`px4-doc-review` references).
   Apply only what has one possible fix: a repeated word, a duplicated line or paragraph, doubled punctuation, broken markup (an unclosed backtick or bold), a misspelt common word (never a British or American variant, or a product name), unit spacing (one change for the page), and links these commits broke.
   Every other finding goes to a review: a fact or missing content to the author; a template-versus-comparator disagreement, and every prose finding, to the reviewer notes.
   Prose findings are never applied or sent to the author directly: the reviewer chooses which to pass on.

### When the PR has no page

In place of commits 1 and 2, create `docs/en/flight_controller/<stem>.md`, named by the filename rule, with the H1 (`# <Manufacturer> <Product>`, the full product name), the badge, the manufacturer warning, the opening description, `## Specifications` with every sub-section, and a placeholder stub for each other skeleton section.
Add it to `SUMMARY.md`, `_sidebar.md` and its category page (`references/sibling-comparison.md`).
Then run commits 3 to 5.
The author review's body asks the author to complete the page, listing what blocks the PR: the submission checklist's `no` items (hero image, pinouts, block diagram, ...).

### Reviews

Both are terse: one sentence per item, and a `suggestion` block where the answer is known.

**Reviewer notes**, for the user, written to a file outside the clone (the session scratchpad when there is one) and shown in chat, in this order:

1. The branch, the commits made (short SHA and message), and whether they were pushed or can be pushed to the PR
2. Placement questions, each with `file:line`: a section placed outside the skeleton, a Specifications entry that fits no label, a section added beyond the template
3. Manufacturer items worth adding to Specifications
4. Proposed additions to "Accepted extra sections" in `references/page-template.md`, for a placed section that will recur on other boards. A proposal only: never edit the template in this mode.
5. The rename, redirect and asset-folder decisions, and the text of a removed Supported Platforms section
6. Template-versus-comparator disagreements
7. Prose findings, as one `Line | Issue | Severity | Suggestion` table sorted by line, for the reviewer to choose which go to the author
8. The author review draft, for the user to edit

**Author review**, drafted, then posted to the PR only after the user approves it and the commits are pushed (line comments must land on lines in the PR's diff at the pushed head):

- One line comment per item, on its line: each `TBD`, each stub still unfilled, each disagreement with a manufacturer document (with a `suggestion`), each board-source correction (the old value and the evidence), each question only the manufacturer can answer.
- Items with no line (a missing hero image or pinout, a file the PR doesn't change, answers to the author's own questions, numbered as they numbered them) go in the review body.
- Apply the user's answers to the reviewer notes first: a placement they reject is moved in a further commit before the review is posted.
- Create it as a pending review (`gh api repos/PX4/PX4-Autopilot/pulls/<n>/reviews`, no `event`) for the user to submit, unless they ask for it posted.
  GitHub allows one pending review per user per PR: if one exists, say so rather than overwrite it.
- End the body with `<!-- ai-review skill=px4-board-doc-review round=initial -->`.
- For a page on `main` with no PR, there's no author review: its items join the reviewer notes, ready for the description of the user's PR.

#### Handoff to px4-doc-review

When `px4-doc-review` handed off the PR, return:

- the board summary lines
- the submission checklist table
- the merged findings, one row per finding, with file, line, issue, severity, suggestion, and evidence
- the below-the-tables notes, except the "prose wasn't reviewed" note

`px4-doc-review` places them in its own report under **Board documentation review**, and handles deduplication against its own lenses.
