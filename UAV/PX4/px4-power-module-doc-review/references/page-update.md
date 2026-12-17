# Updating a page

How to bring an existing power module page up to the template, one approved change at a time.
Read by the main agent only, when the reviewer asks for a page to be updated, fixed or restructured rather than reviewed.

This is the one mode that edits files in the clone, and only the changes the reviewer approves.
Everything else in this skill stays read-only.

## Before the first suggestion

1. **Have a review to work from.**
   If the page hasn't just been reviewed in this conversation, run the review first (`SKILL.md`, Workflow) in the **existing page** form, and show its report.
   The findings are the work list.
2. **Check where the edits will land.**
   `git -C <clone> status --short` and `git -C <clone> branch --show-current`.
   Say which branch the edits go on, and stop to ask if the page already has uncommitted changes you didn't make.
3. **Have the manufacturer facts** (`shared.md`, "Manufacturer facts") filled in, from the product page and the current manual.
   Most of what an old page lacks (chip, shunt, ratings, connectors, pinout, specifications) is there and nowhere else.

## Structure first

When fixing pages on someone else's PR (pushed to their branch), the first commit moves the pages into template form without changing any information, so the reviewer and the author can check it as a pure restructure:

- Sections in skeleton order, every skeleton heading with its anchor; non-template headings renamed (`## Wiring/Connections` to `## Hardware Setup` with `### Wiring`, `## See Also` to `## Further Information`) or their content moved under the right section.
- Specifications relabelled to the template's labels, in their order, colon inside the bold, every value unchanged. Keep any qualifier a relabel would drop ("(switching regulator)").
- Images moved to the template's folder by rename only; compressing or converting them waits for the reviewer, who may want to edit them first.
- A placeholder for each section the page needs but lacks: the heading and anchor, then `<!-- TBD: <what goes there> -->`.
- A placeholder for each required specification label the page lacks, written inline so the list isn't split: `- **Shunt resistor:** <!-- TBD -->`. A comment on its own line between list items ends the list.

Later commits replace the placeholders with what the sources prove, and the rest go to the author: at the end, the questions are posted as one grouped review with line comments anchored to the `TBD` lines.

## One suggestion at a time

Work down the page in skeleton order (`page-template.md`), one section per suggestion, then the listings.
Fixes that are the same on several pages (a manufacturer's range added in one PR, a 6S and a 12S version) are one suggestion covering all of them, when the reviewer is working on all of them.
A usual run:

1. Version badge
2. Opening paragraph (kind, cell range, continuous current, chip)
3. Compatibility note, hero image, and the Firmware Support note when PM-O9 asks for one
4. Where to Buy
5. Specifications, including features PX4 doesn't use
6. Package Contents, if the page has it
7. Module Configuration, if it applies
8. Hardware Setup: Mounting, Pinouts, Wiring
9. Firmware Support, for a digital module
10. PX4 Configuration: enable, shunt and current range, analog scaling, DroneCAN, battery setup link
11. Testing and Troubleshooting, if the page has them
12. Further Information, or removing a `See Also` that holds only the home page
13. `SUMMARY.md`, `power_module/index.md`, then any other listing

Fold a trivial fix on an adjacent line (an image's alt text, a missing space) into the suggestion next to it, and say so.
Unit spacing is one change, not one per line: put a single proposal to the reviewer that fixes every case on the page (`SKILL.md`, "Report"), listing the lines.

Each suggestion gives, in this order:

- **Where**: the section and line, and a count of where this sits in the run ("Suggestion 4").
- **Current** text, when something is being replaced or removed.
- **Proposed** text, in full, as it will appear in the file, using the template's standard wording wherever the template has it.
- **Evidence** for every fact in it: the source file and line, or the manufacturer document and section.
  Follow `shared.md`, "Verification": a manufacturer figure read through `WebFetch` is fetched twice before it goes on the page.
- **Points to decide**: every judgement call in the proposal, each with the alternative.
  Typical ones: the manufacturer and the source give different figures; a vendor feature PX4 doesn't use (keep it marked, or drop it); a chip or shunt no document names; a `See Also` link to drop or keep as "Further Information".

Then ask for approval and stop.
Where `AskUserQuestion` is available, give the proposal as a preview and the alternatives as options, with the recommended one first.
Apply the edit only after the reviewer answers, exactly as approved, and confirm it in one line before the next suggestion.
If the reviewer changes the proposal in their answer ("append '(not supported on PX4)'"), check any fact their change asserts against the source before applying it, and say what you found.

**If it can't be proven, it isn't asserted** (`shared.md`).
When the information for a section can't be found (no purchase link, no shunt value, no FC-side pinout in any manufacturer document), leave the section or the value out, and say what was searched.
The reviewer can supply a fact from their own knowledge, and then it goes in on their say-so.
Add the gap to the questions for the manufacturer, unless the product is discontinued.

**Unproven claims already on the page** are proposed for removal in the suggestion for their section, each named as a point to decide, since the reviewer may know them to be true.
A reviewer can also choose to leave one for the author; record it as a question for the manufacturer.

**Images.**
Compress new or changed images with the project's own tool if the reviewer has one (ask, or use what their notes name), not an ad hoc converter.
Convert a JPG or PNG photo to WebP with it, once it's cropped (`px4-doc-review` `references/style-guide.md`, "Images").
When two pages use byte-identical image files, propose one shared file, check with `grep -rl <name> <clone>/docs --include=*.md` that only these pages use the old names, and remind the reviewer that the new file has to be added to git.

## Diagrams

When a pinout or wiring image is wrong, altered, or for another model, propose replacing it with a diagram drawn for this page rather than leaving the page with none.

- **Draw only what the approved text says.**
  The diagram is a picture of the pinout or wiring table: the same pins, the same connections, nothing extra.
  Draw it after the table for that section is approved, and say that it depicts wiring you haven't tested.
- **SVG**, in the page's assets folder, named `<product>_wiring.svg` or `<product>_pinout.svg`, with a `<title>` and `<desc>` that say in words what is connected to what, a white background so it reads in both light and dark themes.
- **Check it by rendering it** to PNG (`cairosvg` in a scratch virtual environment, or `rsvg-convert`) and looking at it.
- **Leave the old image files in place** unless the reviewer says to delete them: translated pages still reference them until the next translation sync.

## Previewing the page

Offer a live preview when the page has diagrams or large tables, or when the reviewer asks to see it.

- Start the docs site from the clone's `docs/` directory in the background: `node_modules/.bin/vitepress dev . --port <port> --host 127.0.0.1` (the `docs:dev` script in `docs/package.json`).
- Wait for the "Local:" line in its output and take the base path from it: the page is at `<that URL>en/power_module/<page>.html`.
  Confirm the page returns 200 before giving the reviewer the link.
- If the clone has no `docs/node_modules`, say so and ask before installing.
- Stop the server when the work is finished.

## What turns up along the way

Reading the manual and the source closely surfaces things that aren't page edits.
Keep a running list and give it with the suggestion that turned it up, then again in full at the end:

- **Questions for the manufacturer** (never for a discontinued product): what no source settles (monitor chip, shunt value, FC-side connector and pinout, current ratings, dimensions).
- **Driver observations**: a chip or address `i2c_launcher` doesn't probe, a node message the DroneCAN bridge doesn't handle, a board default that conflicts with the module.
  These are never page findings.
- **Shared pages left stale** by the change (`config/battery.md`, which covers only analog setup; a flight-controller page's list of power modules; the DroneCAN hardware list).
- **Contacts**: who could review the page or answer the questions (`shared.md`, "Finding who to ask").

Draft each question or observation as a review comment for the reviewer to post, addressed to a named handle and anchored to the specific line of the diff it's about (`SKILL.md`, Report, "Comment drafts").
Never post one yourself, and never name anyone in a commit message or PR description.

## Finishing

1. **Format check.**
   Run the docs formatter over the edited files (`docs/node_modules/.bin/prettier --check <files>`), and fix what it reports.
   A table whose widest cell changed is re-padded throughout; say so, since the diff then touches every row.
2. **Link check** over the edited files with the project's checker (`npx markdown_link_checker_sc -r .. -d docs -e en -i assets -u docs.px4.io -f <list.json>`, run from `docs/`).
3. **Say what wasn't done**: sections skipped, facts left unverified, files left untracked.
4. **Offer** to re-run the review on the result, and to commit and open a pull request.
5. **Committing and the PR**, only when the reviewer asks.
   Stage only the files this run edited or created, including new images, never whatever else is dirty in the clone.
   Use the clone's own `commit` and `pr` skills when it has them (`.claude/skills/` in PX4-Autopilot); their rules on commit format, sign-off and AI disclosure are the project's and take precedence over any default.
   For PX4-Autopilot that means `docs(power_module): ...`, `git commit -s`, an `Assisted-by: <tool>:<model-id>` trailer, and no `Co-Authored-By` or "generated with" line.
6. **After the PR is open**, give the comment drafts again with the line each attaches to, for the reviewer to post.
