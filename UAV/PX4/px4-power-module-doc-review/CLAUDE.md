# Project conventions

## Line breaks in markdown

Use semantic (sentence) line breaks in every markdown file in this repo, not fixed-width hard wraps.
Break after each sentence, not at an arbitrary column — a paragraph is one sentence per line, not one 80-character line wrapped mid-sentence.
This makes diffs land on the sentence that actually changed instead of reflowing the whole paragraph.

Exceptions: table rows and YAML frontmatter values stay on one line each (markdown tables and YAML don't tolerate a mid-cell break), and fenced code blocks are left exactly as their source formats them.

## Editing this skill

- This skill is modelled on `../px4-gnss-doc-review`, which is modelled on `../px4-rangefinder-doc-review` and `../px4-board-doc-review`: the same Scope → Dispatch → Report shape, the same three lenses, the same report, the same update mode.
  A change to how any of them orchestrates or reports is usually worth making in all four.
- `SKILL.md` orchestrates; `references/*.md` hold the rules each lens applies.
  Changing what a lens checks usually means updating both the lens file and, if the lens's inputs change, the Dispatch prompt in `SKILL.md`.
- Power module facts, the facts worksheet and comparator pages are established once, by the main agent, in Scope, and passed to every lens.
  Don't move that work into a lens: three lenses deriving the chip, the shunt or the detection rules independently will disagree.
- Headings that mean the same as one on a flight-controller, rangefinder or GNSS page use the same heading and anchor (`page-template.md`, "In common with other hardware pages").
  When any of the four templates renames one, change all of them.
  This template differs from the others on purpose in three places, all decided by the maintainer: Where to Buy comes before Specifications (as on most recent power module pages), and Testing and Further Information are optional.
- `references/page-template.md` is the standard: the skeleton, its standard wording, the specification labels, and every numbered check live there, and nowhere else.
  A lens file says which half of a check it owns (completeness: present and well-formed; source-consistency: correct) but never restates the check.
  Check IDs are cited in reports, so don't renumber an existing check; add new ones at the end of their section, and retire an old one by deleting it rather than reusing its ID.
- `references/power-sources.md` holds the reading knowledge: which file settles which claim, the driver parameter table, detection, the Kconfig counts, the Pixhawk power connector, and the module-to-page map.
  The parameter defaults, the `i2c_launcher` device list, the boards that run it, and the board counts go stale: re-read them from the source they cite when a power monitor driver, `i2c_launcher` or a board's power start-up changes, and update the "as of" line.
- Detection and the shunt are the first things to get right.
  A digital module's page is only correct for the flight controllers whose start-up scripts it matches, and only a few boards auto-detect; "detected automatically" with no board named is the commonest wrong claim.
  A shunt left at the 0.5mΩ default on a 0.1mΩ module makes every current reading five times too high, and most pages don't state the shunt.
- No Pixhawk standard defines the digital power port pinout (checked against DS-009, DS-010 and DS-012 in December 2026); only the analog port is in DS-009.
  If a later standard adds one, update `power-sources.md`, "Pixhawk power connector", and PM-N1.
- Read PX4 upstream, never a clone's `origin`.
- The sibling-comparison lens needs two agreeing comparators before a difference is a finding.
  Keep that rule: many power module pages are thin, and copy-paste between manufacturers is common.
- `existing-page-issues.md` is a work list, not a source: no lens reads it and nothing in it is evidence.
  Its claims came from one survey and haven't all been verified; verify before acting on one, and delete an item once it's fixed upstream.
- Review is read-only; `references/page-update.md` is the only place that edits the clone, and only approved changes.
- Manufacturer facts and contacts, like the source facts, are gathered once in Scope.
  A setup page written for another autopilot is evidence about the hardware, never about PX4 configuration.
- Nothing unproven goes onto a page (`shared.md`), including chip part numbers, shunt values and connector parts.
- This skill never reviews prose and never raises a finding on a file under `src/`, `boards/` or `ROMFS/`.
  Prose belongs to `px4-doc-review`, parameter descriptions to `px4-param-review`, driver code to `review-pr` in the PX4-Autopilot repo.
