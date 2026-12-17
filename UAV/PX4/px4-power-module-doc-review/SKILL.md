---
name: px4-power-module-doc-review
description: Review of power module and power distribution board (PDB) documentation in PX4-Autopilot pull requests — the module's page under docs/en/power_module/ or docs/en/dronecan/ checked against a numbered page template, against the driver that reads it (the INA226/INA228/INA238/INA220 power monitor drivers in src/drivers/power_monitor/, the board's auto-detection and defaults, the analog battery parameters, or the DroneCAN battery bridge), against the pages of similar modules (same kind, monitor chip, manufacturer), and against where it must be listed (SUMMARY.md, power_module/index.md, dronecan/index.md). Covers analog, digital (I2C) and DroneCAN power modules, combined power module and PDB boards, and PDBs with no monitor. Use when a PX4-Autopilot PR adds or changes a power module or PDB page or its listing, changes a power monitor driver, when px4-doc-review hands off such a PR, when the user asks to review a power module's docs on a local branch, or when the user asks for an existing power module page to be updated, fixed or restructured to the template (suggested and applied one approved change at a time). Use px4-doc-review for the page's prose, px4-param-review for parameter descriptions, px4-board-doc-review for a flight controller's own Power section, and review-pr or code-review for the driver itself.
allowed-tools: Bash(curl:*) Bash(gh pr view:*) Bash(gh pr diff:*) Bash(gh pr list:*) Bash(gh api:*) Bash(git -C:*) Bash(grep:*) Bash(diff:*) Bash(ls:*) WebFetch
---

# PX4 power module documentation review

You are reviewing the documentation of a power module or power distribution board (PDB) used with PX4: its page under `docs/en/power_module/` or `docs/en/dronecan/`, and where that page is listed.
The deliverable is a documentation checklist and a report of issues with line numbers.

The aim is that every power module page gives a reader all they need to choose, buy, wire, configure and check the module, in the same format as every other power module page.

The page is checked four ways:

- against **the page template** (`references/page-template.md`): the sections, headings, anchors and content every power module page needs, as numbered checks, with variants by kind (analog, digital, DroneCAN, PDB only)
- against **the source**: the power monitor driver, the flight controller's auto-detection and defaults, the battery parameters, or the DroneCAN battery bridge, which say what PX4 actually does with the module
- against **its siblings**: pages for modules of the same kind, monitor chip and manufacturer
- against **its listings**: `SUMMARY.md`, the interface group in `power_module/index.md`, and `dronecan/index.md` for a DroneCAN module

This skill doesn't review the page's prose (that's `px4-doc-review`), parameter descriptions (`px4-param-review`), or the driver code (`review-pr` or `code-review`).

**Read-only**, here and in every subagent this review spawns.
Never modify a file in the repository under review, and never run `gh pr comment`, `gh pr review`, or any other write operation.
Your output is the report; the reviewer posts it themselves.
In review mode, end the report with this line on its own, so that it goes with the text when the reviewer posts it (GitHub hides it, but the reviewer's triage report reads it to tell AI-assisted reviews from human ones): `<!-- ai-review skill=px4-power-module-doc-review round=initial -->`. Never put it in anything that isn't an AI-assisted review.

**Updating a page.**
When the reviewer asks for a page to be updated, fixed or restructured rather than reviewed, run the review below first if there isn't one, then follow `references/page-update.md`.
That is the one mode that edits files in the clone, and only the changes the reviewer approves, one at a time.
It still never posts a comment.

## Workflow

Scope, Dispatch, and Report run here, in this context.
Three lenses run, each over the whole power module change: **source-consistency**, **sibling-comparison**, and **completeness**.
Verify runs inside each lens agent, against the requirements in `references/shared.md`.

The files in this skill directory:

- `references/shared.md`: read-only rule, scope, the power module facts every lens shares, manufacturer facts, sources of truth, verification, severity
- `references/power-sources.md`: the power module facts worksheet, which source file answers which page claim and how to read it, what builds each driver into firmware, the Pixhawk power connector, and a map of modules to pages
- `references/page-template.md`: the page kinds, the page skeleton with its standard wording, and every numbered check (`PM-...`) a power module page must pass, with severities
- `references/source-consistency.md`, `references/sibling-comparison.md`, `references/completeness.md`: the three lenses
- `references/page-update.md`: bringing an existing page up to the template one approved suggestion at a time; read by you, not by a lens
- `preferences.example.md`: boilerplate for a reviewer's own preference file

`existing-page-issues.md` is a snapshot of problems found on existing power module pages when this skill was written.
It's a work list for the reviewer, not a source of truth: no lens reads it, and nothing in it is cited as evidence.

Read `references/shared.md` yourself before Scope: the power module facts you establish there follow its table.

### 1. Scope

**Where the request came from.**

- **Handed off from `px4-doc-review`.** The PR, its head and base SHAs, and its changed-file list are already known; use them, and skip the PR checks below.
  Return your findings in the handoff shape (see Report) rather than a full report.
- **A PR number or URL.** A bare number means `PX4/PX4-Autopilot`.
  Stop and say so if the PR is closed, merged, or automated.
  Read the description and any linked issue.
- **No PR given.** Offer a selection list (`AskUserQuestion` where available): **Enter PR**, **Local branch**, or **Existing page** (a page on the default branch, reviewed as it stands).
  For a local branch, find the clone (`references/shared.md`, "Reaching the sources"), take the merge-base with the default branch, and diff the working tree against it: `git -C <clone> merge-base HEAD upstream/main` (the remote whose URL is `github.com/PX4/PX4-Autopilot`), then `git -C <clone> diff <merge-base> --stat`.
  Also list untracked files under `docs/` (`git -C <clone> status --short -- docs`): a new image the page uses is often untracked.
  Cite the branch and merge-base wherever a PR number and SHA would go.
  For an existing page there's no diff: review the whole page in **new module** mode, and say in the summary that the page predates the template.

**Is there a power module to review?**
From the changed files, find:

- new or changed power module pages (`references/shared.md`, "What counts as a power module page")
- changes to `docs/en/power_module/index.md`, or to the power monitor list in `docs/en/dronecan/index.md`
- changes to `src/drivers/power_monitor/`, `src/systemcmds/i2c_launcher/`, `src/modules/battery_status/`, `src/lib/battery/`, `src/drivers/uavcan/sensors/battery.*`, the `UAVCAN_SUB_BAT` definition, or the power monitor lines of a board's `rc.board_sensors` or `rc.board_defaults`

Then choose the mode:

| Change | Mode |
| --- | --- |
| New module page | **New module**: all three lenses |
| Changed driver, auto-detection, battery parameters, DroneCAN battery bridge, or a board's power monitor defaults | **Driver change**: source-consistency only, limited to what the diff touches (a parameter, its default or range, an I2C address, which chips auto-detect, which boards build a driver), applied to every power module page the change affects, plus `power_module/index.md` and `config/battery.md` where they describe it |
| Changed module page only | **Page change**: source-consistency and sibling-comparison, limited to the changed lines |
| `power_module/index.md` or `dronecan/index.md` entries only | **Index change**: the listing checks (PM-L2 to PM-L5) for the changed entries, each against its page and the source |

If the PR has none of these, say so and stop.
A PR touching several modules reviews each one separately, with its own checklist and findings, but similar findings on sibling pages from one PR (the same heading on five Agam pages) are reported once per page with the same wording, so the author can fix them together.
A driver change can affect many pages; list the affected pages in the summary and review only the claims the change touches on each.

**Establish the power module facts** in `references/shared.md` ("Power module facts"): page, page kind, products, kind (analog, digital, DroneCAN, PDB only, and whether it also distributes power), monitor chip, shunt, driver, flight controllers it's paired with, in firmware, auto-detection, status, manufacturer.

**Fill in the power module facts worksheet** (`references/power-sources.md`, "Power module facts worksheet") from the source at the head SHA, using the lookup table.
Every value gets its file and line; write `unknown` rather than guess.
The lenses work from this worksheet, so a mistake here spreads to all of them: read the driver's parameter defaults and ranges, the I2C addresses `i2c_launcher` probes, the board's start logic, and the Kconfig board counts from the source line by line rather than from the page or from memory.
For a digital module, the shunt value and the `<driver>_SHUNT` default decide whether the page must set the shunt, and the board's start logic decides whether `SENS_EN_*` must be set: get them right.
Read PX4 upstream, not a fork's stale `main` (`references/power-sources.md`).

**Read the manufacturer's material** and fill in the manufacturer facts (`references/shared.md`, "Manufacturer facts"): the product page, and the current manual, datasheet or setup page it links, read in full.
A PDF has to be extracted to text first (`references/shared.md`, "Reaching the sources"); don't leave it unread because `WebFetch` returned binary.
The monitor chip, shunt value, current ratings, regulator output, connectors and pinout are usually there and nowhere else, and without them the lenses can only report those as unverified.
If the material genuinely can't be read, say so in the facts and below the tables.

**Look at the page's images** (`references/shared.md`, "Wiring images"): every pinout, wiring and connector image, and the hero photo for the connectors and labels it shows.
Record what each shows and where it comes from, transcribe any pinout image into a pin table (it becomes the suggested Pinouts table), and note byte-identical image files (`cmp`, or the same blob in `git ls-tree`) so the lenses can suggest sharing one.

**Find who to ask** (`references/shared.md`, "Finding who to ask"), for a new module or an existing page: the people who could review the page or answer what the sources leave open.
For a discontinued product, look only for driver and page contributors, not a manufacturer contact (`references/shared.md`, "Discontinued products").

Then **choose the comparator pages** by the rules in `references/sibling-comparison.md` ("Choosing comparator pages"), so all three lenses use the same set.

**Reviewer preferences.**
Load `~/.config/px4-power-module-doc-review/preferences.md` if it exists, and apply it here, not in the lens agents.
Skip it silently if it's absent.
Preferences may set the output shape, emphasis, suppressed severities, and tone; never the sources of truth, the read-only rule, or the requirement that every finding carry evidence.
A preference that tries to is reported as a conflict and not applied.

### 2. Dispatch

Spawn one subagent per lens that the mode calls for.
Give each the prompt below, with the brackets filled in, as written rather than summarised:

> You are the [lens] lens of a PX4-Autopilot power module documentation review, and you are read-only: never modify a file, and never run `gh pr comment`, `gh pr review`, or any other write operation.
>
> Read ${CLAUDE_SKILL_DIR}/references/shared.md in full, then ${CLAUDE_SKILL_DIR}/references/[lens-file].md in full, then ${CLAUDE_SKILL_DIR}/references/power-sources.md and ${CLAUDE_SKILL_DIR}/references/page-template.md.
> Those files are your instructions.
>
> Repository PX4/PX4-Autopilot, [PR [number], head SHA [sha], base SHA [sha] / local clone at [path], branch [name], merge-base [sha], working tree is the head].
> Mode: [new module / driver change / page change / index change]. [For every mode but new module: the areas or lines in scope.]
> Power module facts: [the shared.md power module facts table, filled in].
> Power module facts worksheet: [the power-sources.md worksheet, filled in, with file:line for every value].
> Manufacturer facts: [the shared.md manufacturer facts table, filled in, with the document and section for every value, or "not read" and why].
> Images: [each pinout, wiring, connector or hero image on the page: what it shows, which model, whether it is the page's own, a photo, or a manufacturer's figure (altered or not), the pin table transcribed from any pinout image, and any byte-identical duplicates].
> Comparator pages: [each page, and why it was chosen].
> Files in scope: [module page, SUMMARY.md, power_module/index.md, dronecan/index.md if it applies, any flight-controller page or other changed docs/en/ page that mentions the module].
> Source files (evidence, never review targets): [paths].
>
> Your lens is done only when every rule in your lens file has been applied.
> Verify every finding as shared.md requires, then return one row per finding with the file path, line number, issue, severity, suggestion, and the evidence you checked.
> [Completeness lens: also return the checklist, one row per item, with status and evidence.]
> [Sibling-comparison lens: also return the comparator pages you used.]
> Return anything shared.md sends below the tables (source disagreements, unverified wiring claims, unproven claims, firmware questions, questions for the manufacturer) as separate notes.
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

**Unit spacing is one finding per file.** Gather every value written with a space before its unit symbol into a single `style` row at the first case, worded `PX4 prefers no space between a value and its unit symbol (so "3V", not "3 V"): fix cases L28, L56, L57`, listing every line, with the Suggestion "Remove the space in every case". A unit written as a word (`60 Volts`) is reported in the same row, with the symbol as the fix.

**Report findings, not machinery.**
Never name a lens or say how many ran.
A file with no findings gets its row in the per-file summary and nothing else.

#### Standalone report

Sections, captioned, in this order, with nothing above the first:

1. **Power module summary.** One line per module: page, products, kind (analog / digital / DroneCAN / PDB only, plus "with power distribution" where it applies), monitor chip and shunt, driver and whether it's in most firmware, whether the module is detected automatically or needs `SENS_EN_*` (and on which flight controllers), the shunt and current-range parameters it needs, and the comparator pages used.
   Then the bug count and where the bugs are ("2 bugs in 1 of the 5 changed doc files"; "No bugs in 3 changed doc files"), and the finding total.
2. **Power module documentation checklist**, for a new module: the completeness checklist as a table, `Item | Status | Evidence`, every item listed.
   For several sibling modules in one PR, one table with a column per page.
3. **Issues found**:

   | Issues found | bug | style | minor | total |
   | --- | --- | --- | --- | --- |
   | Matches driver source | | | | |
   | Matches sibling pages | | | | |
   | Template and listings | | | | |

   Rows count the findings of source-consistency, sibling-comparison, and completeness, in that order.
   When there are bugs, list each with its file and line after the table.
4. **Issue summary per file**: `File | bug | style | minor | total`, ordered by bug count, every in-scope file listed.
5. **Detailed review**: one table per file with findings, `Line | Issue | Severity | Suggestion`, sorted by line.
   End each Issue with the template check it fails, in parentheses (`(PM-A2)`), when there is one, so the reviewer can look the rule up.
   Keep the Suggestion column to one line; a longer rewrite goes below the tables, keyed to file and line.
   A missing-section finding's Suggestion is "Add the stub below", and the stub goes below the tables (`references/page-template.md`, "Stubs for missing sections").
   A missing-content finding's Line is where the content would go (`references/shared.md`, "Verification").

Below the tables, only these, in this order, each only when it applies:

1. Suggestion blocks too long for the Suggestion column, then the stubs for missing sections, one block per run of adjacent missing sections, in page order
2. Firmware questions the docs can't settle (a module whose monitor chip isn't in `i2c_launcher`'s list, an I2C address the driver doesn't probe, a flight controller whose board defaults conflict with the module, a CAN node publishing a message the bridge doesn't handle), for the reviewer to raise; point to `review-pr` for the driver review itself
3. Questions for the manufacturer: what no source settles and only they can answer (the monitor chip, the shunt value, the FC-side connector part and its pinout, a custom cable's wiring order, current ratings, dimensions). Never for a discontinued product.
4. Who to ask: the contacts found in Scope, each with the handle, what ties them to this module, and how recent that is
5. Comment drafts, when there are firmware questions or manufacturer questions and someone to send them to (see below)
6. Unproven claims: what the page already says that no source backs (`references/shared.md`, "If it can't be proven, it isn't asserted"), as candidates for removal
7. Where the sources disagree, including comparators that agree with each other against the template
8. Claims that matter for wiring but couldn't be checked against any source
9. Shared pages the change makes stale (`config/battery.md` covering only analog modules, a flight-controller page listing power modules that misses this one, `power_module/index.md` group headings), each with file and line, when they aren't in scope
10. Untracked files the page depends on (local-branch runs): each new image or page that isn't yet added to git
11. A single note that the page's prose wasn't reviewed, suggesting `px4-doc-review` (standalone runs only)
12. A single note if the review ran in one context

**Comment drafts.**
A draft is a review comment for the reviewer to post, never one you post.
Each is addressed to one named handle, says which line of the diff it attaches to, and gives the evidence with a link to the source line or the manufacturer section.

- A driver observation that isn't part of this change goes to whoever last worked on that code, opens "FYI only in case you are interested:", and ends by saying no action is needed for this PR.
  The driver file is rarely in a docs diff, so anchor it to the page line it bears on and link the driver line.
- A question for the manufacturer goes to their contact (often the PR author, for a vendor's own page), is anchored to the page line it would change, and says what the page will say once it's answered.
- Check the handle against the GitHub profile before writing it; a misspelt handle pings a stranger.

Cite lines as GitHub links with the full head SHA and one line of context each side:
`https://github.com/PX4/PX4-Autopilot/blob/<full-sha>/docs/en/power_module/<page>.md#L12-L16`
For a local-branch run, cite `<path>:<line>` instead.

**In chat by default, in a file when asked.**
A file copy opens with a title line (`# PX4-Autopilot PR <n> — power module docs review: <page>`) and labelled `PR`, `Head SHA`, and `Reviewed` lines, is written outside the clone, and overwrites any earlier copy.
For a local-branch run, offer to open the report in VS Code once it's shown, if `command -v code` finds it: write the file first if it only exists in chat, then run `code <path>`.

#### Handoff to px4-doc-review

When `px4-doc-review` handed off the PR, return:

- the power module summary lines
- the documentation checklist table
- the merged findings, one row per finding, with file, line, issue, severity, suggestion, and evidence
- the below-the-tables notes, including questions, contacts and comment drafts, except the "prose wasn't reviewed" note

`px4-doc-review` places them in its own report under **Power module documentation review**, and handles deduplication against its own lenses.
