---
name: px4-doc-review
description: Editorial review of PX4-Autopilot documentation pull requests (docs/en/ in the PX4/PX4-Autopilot repo), including a check of their links. Use when the user asks for a review or doc review on a PX4-Autopilot PR touching docs/en/, or pastes a PX4-Autopilot PR URL or number. Also use when the user asks for a link check of the PX4 docs, or for broken links in them to be found or fixed, on main or a local branch. Use code-review instead when the PR changes only firmware source, build, or CI machinery with no docs/en/ changes; a PR that changes parameter descriptions is handed to px4-param-review.
allowed-tools: Bash(gh pr view:*) Bash(gh pr diff:*) Bash(gh pr list:*) Bash(gh api:*) Bash(git -C:*) Bash(grep:*) Bash(yarn linkcheck:*) Bash(npx markdown_link_checker_sc:*) Bash(tar -x:*)
---

# PX4 documentation PR review

You are reviewing PX4-Autopilot documentation (`docs/en/`) for editorial and technical correctness.
This is prose review, not code review: the deliverable is a report of issues with line numbers.

**Read-only**, here and in every subagent this review spawns.
Never modify a file in the repository under review, and never run `gh pr comment`, `gh pr review`, or any other write operation.
The one file you may create is the report itself, only when the reviewer asks for it and only outside the clone.
Scratch files for the link check (a file list, an extract of the PR's docs) go in a scratch directory outside the clone too.
Your output is the report; the reviewer posts it to GitHub themselves, after reading it.
In review mode, end the report with this line on its own, so that it goes with the text when the reviewer posts it (GitHub hides it, but the reviewer's triage report reads it to tell AI-assisted reviews from human ones): `<!-- ai-review skill=px4-doc-review round=initial -->`. Never put it in anything that isn't an AI-assisted review.
You will offer to open the report in an editor, such as VSCode if this is supported. 

**Standalone link check.**
When the reviewer asks for a link check of their own checkout rather than a review of a PR, skip the workflow below and follow `references/link-check.md` alone.
That is the one mode that may edit files, and only to apply the link fixes and link-checker ignore entries the reviewer accepts, and to record those fixes for old versions of the docs.

**Commits and pull requests.**
When the reviewer asks you to commit those changes or open a pull request for them, every commit message and the PR title must use the PX4 conventional-commit format, which [Commits and Commit Messages](https://docs.px4.io/main/en/contribute/code#commits-and-commit-messages) and `CONTRIBUTING.md` require for all commits and PR titles:

```
type(scope): short description of the change
```

- **type** is `docs` for a change to documentation only, which covers `docs/en/` and `docs/_link_checker_sc/`.
  A fix made in a generated page's source takes the type and scope of that source instead, such as `docs(param)` for a parameter description or `docs(msg)` for a uORB message comment.
- **scope** is the docs area affected: the folder under `docs/en/`, such as `docs(dev_setup)` or `docs(gps)`, or `docs(boards)` for pages under `flight_controller/`.
  The scope is required: CI's PR title check (`Tools/ci/conventional_commits.py`) rejects `docs: ...`.
  When a change spans several areas, use the primary one, as `CONTRIBUTING.md` requires, or `docs(links)` for a sweep of link fixes.
- **description** is imperative and at least 5 characters, such as `fix broken CUAV doc links`.
- The PR title covers every commit in it, since PRs are squash-merged and the title becomes the commit on `main`.
- A commit containing AI-assisted content ends with the `Assisted-by: NAME:MODEL` trailer that [AI Assistants](https://docs.px4.io/main/en/contribute/ai_assistants#disclosure-required) requires, and no `Co-Authored-By` naming an AI.

When the clone provides `commit` and `pr` skills (PX4-Autopilot does, under `.claude/skills/`), use them: they apply the same format and handle branching, sign-off and the PR body.

Before committing changes you have applied, whether link fixes from a standalone link check or suggestions the reviewer asked you to apply, run the final pass (`references/final-pass.md`) over the edited files and fix what it finds.
When the reviewer has asked you to make the changes, put unit spacing to them as one change that fixes every case on the page, listing the lines, not one change per line.

## Workflow

Scope, Dispatch, and Report run here, in this context.
Two lenses apply to every changed file — grammar-style and structural — and exactly one **accuracy** lens applies per file, chosen by which part of the docs tree it's in, routed by the table in `references/shared.md`.
Verify runs inside each lens agent, against the requirements in `references/shared.md`.
After the lenses and the link check, and once their findings are merged, one final pass checks that the changes were applied consistently and still read through in context.

The files in this skill directory:

- `references/shared.md`: the read-only rule, sources of truth and how to reach them, the category routing table, verification, and severity definitions
- `references/style-guide.md`: the PX4 documentation style guide, extracted and rewritten as checkable rules
- `references/grammar-style.md`, `references/structural.md`: the two universal lenses
- `references/accuracy-hardware.md`, `references/accuracy-flight-behavior.md`, `references/accuracy-developer.md`, `references/accuracy-simulation.md`, `references/accuracy-contribute.md`: one lens per doc category
- `references/final-pass.md`: the final pass, which checks that changes were applied consistently and that each changed page reads through in context
- `references/link-check.md`: running the project's link checker, triaging what it reports, and researching fixes; read by you, not by a lens
- `preferences.example.md`: boilerplate for a reviewer's own preference file

Read `references/shared.md` yourself before reporting: merging findings and counting the triage table both depend on the severity definitions and the routing table.

### 1. Scope

**A local branch instead of a PR.** When the reviewer asks for a review of a branch rather than a PR, diff the branch against its merge-base with `main` (`git merge-base HEAD upstream/main`, or `origin/main`), and fill the lens prompts' PR slots with the branch name, merge-base and head SHA.
There is no PR description or linked issue to read; say so below the tables.
When a commit on the branch only moves text (a restructure's first commit), tell the lenses to review the whole page as if every line had changed.
Hand board, rangefinder, GNSS and power module pages to their skills in their local-branch modes.

A bare PR number means `PX4/PX4-Autopilot`; any other repo has to be named, as `owner/PX4-Autopilot#456` or a full URL (a PR opened from a fork is still identified by its number on `PX4/PX4-Autopilot`, since that's the base repo the PR lives against).

Stop and say so if the PR is closed, merged, a draft, or automated (dependency bumps, metadata regeneration, Crowdin translation sync, bot commits).

Read the PR description and mine it for what the change is and why.
When it's empty, note that in the report and review anyway.

**A linked issue is part of the scope.**
When the description links or closes an issue, read the issue and judge the PR against what it asked for: solved, partially solved, or not addressed.
When it's partial, list what the issue asked for that the PR doesn't do.

**Filter to `docs/en/`.**
Take the PR's full changed-file list, but only `docs/en/**` files are reviewed.
A file under `docs/<other-lang>/` is flagged once by the structural lens as a bug (see `references/structural.md`) rather than reviewed as prose.
A non-doc file changed in the same PR (`src/`, `boards/`, `msg/`, ...) is never reviewed itself, but its diff is a sources-of-truth input — read it before dispatching, since it's the highest-precedence evidence for whatever the docs change describes.
The exception is generated docs (module, parameter, airframe and uORB message references; see Generated docs in `references/shared.md`).
For those, ignore the generated page's diff and review the prose in its source instead, passing the source files to the lens agents as files to review.

**uORB messages go to `px4-uorb-review`.**
When the PR changes `msg/*.msg` or `msg/versioned/*.msg`, or their generated `docs/en/msg_docs/` pages, don't review them with this skill's lenses.
Run the `px4-uorb-review` skill on the same PR for those files instead, since it holds the uORB documentation standard and runs the message doc generator.
Include its findings in this report as their own captioned section, **uORB message review**, after the detailed per-file review, and leave the `.msg` files and `msg_docs` pages out of this skill's triage and per-file tables.

**Parameter descriptions go to `px4-param-review`.**
When the PR adds or changes a parameter definition (a `module.yaml` or `*_params.yaml` under `src/` whose change touches a `parameters:` definition, or a `PARAM_DEFINE_*` comment block in a `.c` file), or changes `docs/en/advanced_config/parameter_reference.md`, don't review the parameter text with this skill's lenses.
Run the `px4-param-review` skill on the same PR instead, passing it the PR number, head and base SHAs, and changed-file list: it holds the parameter description standard, checks every rewritten description for lost facts, and runs the schema validator.
Include its findings as their own captioned section, **Parameter description review**, after the detailed per-file review and after any board, rangefinder, GNSS or power module section, before any uORB section: its triage lines (parameter counts and size change), then its findings as per-file tables in this skill's format, then its dropped-content note.
Leave the definition files and the parameter reference out of this skill's triage and per-file tables, and add one line to the triage summary giving its bug count, so the opening count isn't read as the whole PR's.
A changed `docs/en/` page that mentions a parameter is still this skill's to review; the flight-behavior lens checks what it says about the parameter.

**Flight-controller boards also go to `px4-board-doc-review`.**
When the PR adds or changes a board directory (`boards/<vendor>/<board>/`, one containing a `default.px4board`), or adds or changes a board's page under `docs/en/flight_controller/` (any page there except `autopilot_*.md`, `index.md`, `pixhawk_series.md` and `silicon_errata.md`), run the `px4-board-doc-review` skill on the same PR as well, passing it the PR number, head and base SHAs, and changed-file list.
It checks the page against the board's source files, its sibling pages, and the board support guide; this skill's lenses still review the page's prose as normal.
Include what it returns as its own captioned section, **Board documentation review**, after the detailed per-file review and before any uORB section: its board summary lines, its submission checklist, then its findings as per-file tables in this skill's format.
Where one of its findings and one of this skill's describe the same problem on the same line, keep it in the Board documentation review section only, with the higher severity.
Its findings stay out of this skill's triage and per-file tables; add one line to the triage summary giving its bug count, so the opening count isn't read as the whole PR's.
A request to restructure a board page onto the template, or to give a board PR a page, isn't a review: stop and point the reviewer to `/px4-board-doc-review restructure PR <n>`, since this skill is read-only.

**Rangefinders also go to `px4-rangefinder-doc-review`.**
When the PR adds or changes a driver directory under `src/drivers/distance_sensor/`, adds or changes a rangefinder's page (a page nested under `sensor/rangefinders.md` in `docs/en/SUMMARY.md`, whether it lives in `docs/en/sensor/` or `docs/en/dronecan/`), or changes `docs/en/sensor/rangefinders.md`, run the `px4-rangefinder-doc-review` skill on the same PR as well, passing it the PR number, head and base SHAs, and changed-file list.
It checks the page against the driver's source, its sibling pages, its listings, and a page template shared by every rangefinder page; this skill's lenses still review the page's prose as normal.
Include what it returns as its own captioned section, **Rangefinder documentation review**, after the detailed per-file review and after any board section, before any parameter or uORB section: its rangefinder summary lines, its documentation checklist, then its findings as per-file tables in this skill's format.
Where one of its findings and one of this skill's describe the same problem on the same line, keep it in the Rangefinder documentation review section only, with the higher severity.
Its findings stay out of this skill's triage and per-file tables; add one line to the triage summary giving its bug count, so the opening count isn't read as the whole PR's.

**GNSS receivers also go to `px4-gnss-doc-review`.**
When the PR adds or changes a GNSS receiver's page (a page nested under `gps_compass/index.md` or `gps_compass/rtk_gps.md` in `docs/en/SUMMARY.md`, whether it lives in `docs/en/gps_compass/` or `docs/en/dronecan/`), changes the device tables or protocol sentences in `docs/en/gps_compass/index.md` or `docs/en/gps_compass/rtk_gps.md`, or changes `src/drivers/gps/` (including its `devices` submodule), `src/drivers/gnss/septentrio/`, or a GNSS CAN-node board, run the `px4-gnss-doc-review` skill on the same PR as well, passing it the PR number, head and base SHAs, and changed-file list.
It checks the page against the GPS driver and protocol source, its sibling pages, its listings, and a page template shared by every GNSS page; this skill's lenses still review the page's prose as normal.
Include what it returns as its own captioned section, **GNSS documentation review**, after the detailed per-file review and after any board or rangefinder section, before any parameter or uORB section: its GNSS summary lines, its documentation checklist, then its findings as per-file tables in this skill's format.
Where one of its findings and one of this skill's describe the same problem on the same line, keep it in the GNSS documentation review section only, with the higher severity.
Its findings stay out of this skill's triage and per-file tables; add one line to the triage summary giving its bug count, so the opening count isn't read as the whole PR's.

**Power modules also go to `px4-power-module-doc-review`.**
When the PR adds or changes a power module or power distribution board page (a page nested under `power_module/index.md` in `docs/en/SUMMARY.md`, whether it lives in `docs/en/power_module/` or `docs/en/dronecan/`), changes `docs/en/power_module/index.md` or the power monitor list in `docs/en/dronecan/index.md`, or changes `src/drivers/power_monitor/` or `src/systemcmds/i2c_launcher/`, run the `px4-power-module-doc-review` skill on the same PR as well, passing it the PR number, head and base SHAs, and changed-file list.
It checks the page against the power monitor drivers, the flight controllers' detection and defaults, its sibling pages, its listings, and a page template shared by every power module page; this skill's lenses still review the page's prose as normal.
Include what it returns as its own captioned section, **Power module documentation review**, after the detailed per-file review and after any board, rangefinder or GNSS section, before any parameter or uORB section: its power module summary lines, its documentation checklist, then its findings as per-file tables in this skill's format.
Where one of its findings and one of this skill's describe the same problem on the same line, keep it in the Power module documentation review section only, with the higher severity.
Its findings stay out of this skill's triage and per-file tables; add one line to the triage summary giving its bug count, so the opening count isn't read as the whole PR's.

If no file under `docs/en/` changed, say so and stop: this skill has nothing to review.
The exception is a PR whose only in-scope changes are ones handed off above (parameter definitions, uORB messages, a board directory, a rangefinder driver directory, the GPS driver, or a power monitor driver): run those skills and give their reports as the whole review.

**Reviewer preferences.**
Load `~/.config/px4-doc-review/preferences.md` if it exists and apply it here, not in the lens agents.
Skip it silently if it's absent.

Preferences may set five things: the shape of the output (tables or lists, which columns, what to group by, whether to include the triage summary), where to place extra emphasis, which severities to suppress, questions to establish before reviewing, and tone.

Preferences may not override the sources of truth or their precedence, the read-only rule, or the requirement that every finding carry evidence.
A preference that tries to is reported as a conflict and not applied.

Every changed `docs/en/` file gets reviewed.

**Route and batch.**
For each changed `docs/en/` file, look up its category in the routing table in `references/shared.md` by its top-level folder under `en/`, and group files by category — this produces a fixed set of per-category file lists before anything is dispatched, so an accuracy lens is never handed a file outside its own category.
Within each category, and separately for the grammar-style pass, fill batches to roughly **1500 changed lines**, giving a file whose own diff exceeds that a batch to itself.
Structural runs unbatched over every changed `docs/en/` file, the same way grammar-style and the accuracy lenses are batched.

When the PR needs more than one batch total, say how many and ask the reviewer how to proceed: every batch in turn, or a subset of files they name.

### 2. Dispatch

Spawn one subagent per lens instance: one grammar-style pass per batch, one structural pass unbatched, and one accuracy pass per category present in the diff (further split into batches if a single category exceeds the line budget).

Each accuracy subagent's file list is exactly the batch computed for its category in Route and batch above — never the full PR's changed-file list, and never another category's files.
A file that straddles two categories still goes to exactly one subagent, the one for its routed category (see `references/shared.md`'s note on straddling files); it does not get reviewed twice by two accuracy lenses.

Give each agent the prompt below, filling the bracketed slots.
Pass it as written rather than as your own summary of it: the agent's rules come from the files it reads, and a paraphrase drops the ones you happen not to restate.

> You are the [lens] lens of a PX4-Autopilot documentation review, and you are read-only: never modify a file, and never run `gh pr comment`, `gh pr review`, or any other write operation.
>
> Read ${CLAUDE_SKILL_DIR}/references/shared.md in full, then ${CLAUDE_SKILL_DIR}/references/[lens-file].md in full.
> Those two files are your instructions.
> Load only the sources they name, once for your whole assignment rather than once per file.
>
> Repository PX4/PX4-Autopilot, PR [number], head SHA [sha], base SHA [sha].
> Your assignment is [every changed docs/en/ file in the PR / this batch / this category's batch]: [file paths].
> Review only the files listed above — nothing else changed in this PR is yours to check.
> [If the PR also changes non-doc files, list them here as context: these are a source of truth per shared.md, not files to review, and its Validating the docs against the code section says how to check the docs against them in both directions.]
>
> Work the diff systematically.
> Your lens is done only when every rule your file names has been applied to every changed line you hold.
> Eight rules out of ten is not done.
>
> Verify every finding as references/shared.md requires, then return one row per finding, carrying the file path, the line number, the issue, the severity, the suggestion, and the evidence you verified against.
> If you find nothing, say so rather than returning prose.

`${CLAUDE_SKILL_DIR}` is this skill's own directory, and Claude Code substitutes it for you.
On a harness that leaves it unsubstituted, replace it yourself with the absolute path of the directory this file was loaded from.
Never pass a relative path: the working directory during a review is the `PX4-Autopilot` clone, not the skill directory, so a relative read fails and the lens then runs with no rules at all.

**Link check.**
While the lenses run, run the link check yourself over the PR's changed `docs/en/**/*.md` files at the head SHA, as `references/link-check.md` describes, and research a fix for each finding it keeps.
Its findings merge into the report as structural findings.

**Final pass.**
When every lens has returned and the link check is done, merge their findings as the Report step describes.
Then spawn one more subagent for the final pass, with this prompt, filling the bracketed slots:

> You are the final pass of a PX4-Autopilot documentation review, and you are read-only: never modify a file, and never run `gh pr comment`, `gh pr review`, or any other write operation.
>
> Read ${CLAUDE_SKILL_DIR}/references/shared.md in full, then ${CLAUDE_SKILL_DIR}/references/final-pass.md in full.
> Those two files are your instructions.
>
> Repository PX4/PX4-Autopilot, PR [number], head SHA [sha], base SHA [sha].
> The changed docs/en/ files are: [file paths].
> The review's merged findings so far are: [the merged rows, each with file, line, issue, severity and suggestion].
>
> Return new findings in the lens row shape, and corrections to the existing rows separately, as final-pass.md describes.

Add its new findings to the merged set and apply its corrections to the rows they name, before writing the report.

**Work silently.**
Say nothing between dispatching and the report itself: no plan, no "dispatching the lenses", no per-lens status, no "waiting on results", no count of what has come back.
The harness already shows the reviewer that tool calls are running, and the report is the first thing you write.

**Without subagents.**
On a harness that can't spawn them, read `references/shared.md`, `references/style-guide.md`, `references/grammar-style.md`, `references/structural.md`, and the accuracy file for each category present, then run the lenses in sequence over the whole PR, one lens at a time, holding to the same verification and the same return shape — and still apply each accuracy file only to that category's files, matching what Route and batch would have assigned it.
Then merge the findings and run `references/final-pass.md` last, over the merged set.
Add one line below the tables saying the review ran in a single context, because the lenses no longer shield each other's findings from one another.

### 3. Report

Collect what the lens agents returned and merge it: two lenses can catch one problem, so same file and same line describing the same problem is one row, keeping the more specific evidence and the higher severity.
Two genuinely different problems on one line stay two rows.
**Unit spacing is one finding per file.** Gather every value written with a space before its unit symbol into a single `style` row at the first case, worded `PX4 prefers no space between a value and its unit symbol (so "3V", not "3 V"): fix cases L28, L56, L57`, listing every line, with the Suggestion "Remove the space in every case". A unit written as a word (`115200 baud`) isn't a case.
Then add the final pass's new findings and apply its corrections (Dispatch, "Final pass").

The report has three captioned sections in this order: **PR triage summary**, **Issue summary per file**, and **Detailed per-file review of changed lines**.
Caption each one, so a reviewer scrolling knows which is which.
Open at the triage summary, with no header block ahead of it: no PR title, author, state, head SHA, review date, or batch count, since the reviewer already knows what they asked you to review.

**In chat by default, in a file when asked.**
A reviewer who asks for the report as a file, or whose preferences set a path, gets the same three sections written there and a one-line confirmation in chat.
A file is read away from this conversation, so that copy opens with a title line naming the PR number and its own title, then three labelled lines and nothing else:

```markdown
# PX4-Autopilot PR 24601 — Fix ROMFS airframe link in VTOL config page

- PR: https://github.com/PX4/PX4-Autopilot/pull/24601
- Head SHA: fada6198026a53cd77293b8b551d06da8edfbb07
- Reviewed: 2026-09-02
```

Label all three, so none of them reads as loose text, and put nothing else above the triage summary.
The title is what identifies the file in a directory of them.
Write it outside the clone under review, and overwrite the path rather than editing around what's already in it.

**Report findings, not machinery.**
The reviewer reads the report to judge the PR, so nothing in it describes how the review ran.
Never name a lens, say how many ran, or write that something was confirmed, cross-checked, or verified by one: that a finding is in the report already means it passed verification.
A file with no findings gets its row in the per-file summary and nothing else: no section of its own in the detailed review, no heading, and no line saying it was checked and came back clean.

**PR triage summary.**

It answers one question: does this PR need the reviewer's attention, and where.
Count it from the merged findings, so the totals match the tables.

Open with the bug count and where the bugs are, as "2 bugs in 1 of the 3 changed files", so the count of files carrying a bug is never read as the count of files changed.
With no bugs at all, say "No bugs in 3 changed files": "0 bugs in 0 of 3 changed files" reads as though only some of the files were reviewed.
Match singular and plural to the numbers, so one changed file is "1 changed file".
Follow it with the changed-line and finding totals.
When the PR links an issue, add one line for whether it solves it, and when partial, what it leaves undone.

| Issues found | bug | style | minor | total |
| ------------ | --- | ----- | ----- | ----- |
| Structural | | | | |
| Style guide | | | | |
| Technical accuracy | | | | |
| Consistency and context | | | | |

The `total` column sums each row, so the reviewer can see which area accounts for the bulk; the four row totals add up to the finding total in the opening line.

Label the rows by area, never "Template compliance" or "Style guide compliance": the cells count failures, so a compliance label makes `0` read as zero compliance when it means zero issues.

Four rows, in that order, and no others:

- Grammar, spelling and audience-level findings count under Style guide, alongside the emphasis, heading and formatting rules, since they all come from the grammar-style lens.
- Every accuracy-lens finding, regardless of category, counts under Technical accuracy.
- The final pass's new findings count under Consistency and context.
  A correction it makes to an existing row leaves that row in its own area.

When there are bugs, close the section by listing every one, each with its file and line, so the reviewer can judge the count instead of trusting it.
When there are none, close the section after the table: the opening line already said so, and a line reading "No bug-severity findings" repeats it.

**Issue summary per file.**

| File | bug | style | minor | total |
| ---- | --- | ----- | ----- | ----- |

Ordered by bug count, so the file needing the most attention sits at the top.
Every changed `docs/en/` file gets a row, including the ones with no findings.

**Detailed per-file review of changed lines.**

One table per changed file that has findings, the file path as a heading above it, each table sorted by line number ascending.
A file with no findings appears only in the per-file summary above, so this section skips it entirely.

Severity is defined in `references/shared.md`, and the lens agents assign it by those definitions; a merge keeps the higher of the two.

**Example rows**, for a flight-mode config page hunk:

| Line | Issue | Severity | Suggestion |
| ---- | ----- | -------- | ---------- |
| 24 | `MPC_LAND_SPEED` default given as `0.7 m/s`; source (`src/modules/mc_pos_control/PositionControl.cpp`) defines it as `0.5` | bug | Correct the default to `0.5 m/s` or update the source reference |
| 41 | "The vehicle will land, using the descent rate to control the approach": `using` attaches to the vehicle, which doesn't use the descent rate | style | "The vehicle lands, controlling its approach with the descent rate." |
| 58 | Section heading "Landing behaviour" uses sentence case | style | Use First Letter Capitalisation: "Landing Behaviour" |

Other requirements:

- **One issue per row.** Never split a single sentence's problem across rows.
- **One row per line**, unless the extra problems on it carry different severities.
  Three rows on one line reads as piling on, so fold same-severity problems into one row that names each of them, and keep a `bug` in a row of its own.
- Write each row so it's clear to the **author**, not just to you.
  If a row is hard to parse, rewrite it.
- **Keep the Suggestion column to one line.** Name the fix there, in a phrase or a short sentence.
  A rewrite longer than that goes below the tables as a suggestion block, keyed to its file and line, because a wide column is what makes a report hard to read.

**What goes below the tables.**
No closing remarks; the summary opens the review and the tables carry it.
These ten are permitted, in this order, each only when it applies:

1. Suggestion blocks too long for the Suggestion column, each keyed to its file and line
2. Pre-existing issues on lines this PR didn't change (the Verify section of `references/shared.md`), including pre-existing link-check findings
3. Pages this PR doesn't change that its code change makes stale (Validating the docs against the code in `references/shared.md`), or that should cover or link to the change and don't (Coverage and inbound links in `references/structural.md`), each with its file and line
4. Link-check notes: external errors with no fix to suggest, permanent redirects to a 404 or generic page (the Triage section of `references/link-check.md`), and external link fixes not recorded for old versions (Recording fixes for old versions in the same file)
5. Where the sources disagree (the Sources of truth section of `references/shared.md`)
6. A cross-vehicle-type or cross-simulator inconsistency noted by an accuracy lens as a question for the reviewer, rather than a finding on the changed lines themselves
7. A single note if a changed folder wasn't in the routing table (the Category routing section of `references/shared.md`)
8. A single note if the PR description was empty (the Scope step)
9. A single note if the review ran in one context rather than one subagent per lens (the Dispatch step)
10. A one-line offer to run the link check with external links on, over the changed files

To cite a line as a GitHub link, use the head SHA in full, not abbreviated, and a range with one line of context on each side:
`https://github.com/PX4/PX4-Autopilot/blob/<full-sha>/docs/en/.../index.md#L12-L16`
