# px4-power-module-doc-review

A Claude Code skill for reviewing the documentation of a power module or power distribution board (PDB) in a [PX4-Autopilot](https://github.com/PX4/PX4-Autopilot) pull request.

A power module PR usually adds a page under `docs/en/power_module/` (or `docs/en/dronecan/` for a DroneCAN module), an entry in `power_module/index.md`, and an entry in `SUMMARY.md`.
Much of what the page says is settled by PX4's source: which `SENS_EN_*` parameter enables the module's monitor chip, whether the reader's flight controller finds it by itself, what shunt and current range the driver assumes, the analog scaling parameters, and what a DroneCAN module needs.
Vendor pages often get exactly these things wrong, typically by copying another manufacturer's page, and rarely say which kind of power port the module needs or how its flight-controller cable is wired.
This skill checks:

- **Against a page template**: a skeleton page with standard wording, a fixed set of specification labels marked required or optional per kind, and numbered checks (`PM-O8`, `PM-A3`, `PM-N1`, ...) covering every section, heading, anchor and required piece of content, each with a severity, with variants by kind (analog, digital, DroneCAN, PDB only) and for boards that also distribute power
- **Against the source**: the INA226/INA228/INA238/INA220 drivers and their parameters, `i2c_launcher` auto-detection and the flight-controller start-up scripts and defaults, the analog battery parameters and board defaults, the DroneCAN battery bridge, and which boards build each driver
- **Against its siblings**: pages for modules of the same kind, chip and manufacturer, including text copied from a sibling that's no longer true
- **Against its listings**: `SUMMARY.md`, the interface groups in `power_module/index.md`, and `dronecan/index.md`

It doesn't review the page's prose (that's [px4-doc-review](../px4-doc-review)), parameter descriptions ([px4-param-review](../px4-param-review)), or the driver code (that's `review-pr` in the PX4-Autopilot repo, or `code-review`).

`px4-doc-review` hands power module PRs to this skill and includes its findings in its own report, the same way it hands boards to [px4-board-doc-review](../px4-board-doc-review), rangefinders to [px4-rangefinder-doc-review](../px4-rangefinder-doc-review) and GNSS receivers to [px4-gnss-doc-review](../px4-gnss-doc-review), which this skill is modelled on.
You can also run it on its own.

It can also **update** an existing page: after a review, it works down the page in template order and proposes one change at a time with its evidence, applying each only when you approve it.

## Skill structure

```
px4-power-module-doc-review/
├── SKILL.md                        # the main agent's instructions: scope, dispatch, report
├── references/
│   ├── shared.md                   # read by every lens: read-only rule, scope, power module facts, sources, severity
│   ├── power-sources.md            # facts worksheet; which source file answers which claim; driver parameters; detection; firmware keys; Pixhawk power connector; module-to-page map
│   ├── page-template.md            # page kinds, skeleton with standard wording, specification labels, every numbered check
│   ├── source-consistency.md       # lens: page claims vs source
│   ├── sibling-comparison.md       # lens: page vs kind, chip and manufacturer siblings
│   ├── completeness.md             # lens: template presence/form checks, documentation checklist, listings
│   └── page-update.md              # updating an existing page, one approved suggestion at a time
├── existing-page-issues.md         # work list of problems on existing power module pages (not read by the review)
├── preferences.example.md          # boilerplate to copy to ~/.config/px4-power-module-doc-review/preferences.md
└── README.md                       # this file
```

## Sources of truth

In precedence order, from `references/shared.md`:

1. The source in the PR: the power monitor drivers and their parameters, `i2c_launcher`, the flight controllers' start-up scripts and defaults, the battery parameters, the DroneCAN battery bridge
2. The Pixhawk connector standard (DS-009) for the analog power port
3. The PX4 docs' shared pages (`power_module/index.md`, `config/battery.md`, `dronecan/index.md`)
4. The page template (`references/page-template.md`)
5. Comparator pages, when at least two agree
6. Manufacturer material the page links (never as a source for PX4 configuration)
7. The rest of this skill

## Installing

Symlink the skill into Claude Code's skills directory:

```bash
ln -s ~/github/hamishwillee/my-work-ai-skills/UAV/PX4/px4-power-module-doc-review ~/.claude/skills/px4-power-module-doc-review
```

Optionally copy the preferences file:

```bash
mkdir -p ~/.config/px4-power-module-doc-review
cp ~/.claude/skills/px4-power-module-doc-review/preferences.example.md ~/.config/px4-power-module-doc-review/preferences.md
```

## Requirements

- **`gh` CLI**, authenticated.
- **A local clone of `PX4-Autopilot`**, strongly recommended: the review reads the drivers, board scripts and comparator pages, which is slow over the API.
- **A way to read PDFs**, for manufacturer datasheets: `pdftotext` (poppler-utils), or `uv` or Python with `venv` so `pypdf` can be used from a scratch directory.

## Using

```
/px4-power-module-doc-review <PR number>
```

With no PR, it offers **Enter PR**, **Local branch** or **Existing page**; a local-branch run diffs your working tree against the default branch.

To update a page rather than review it, ask for that: "update `power_module/<page>.md` to the template".

## Output

1. **Power module summary**: page, products, kind, chip and shunt, driver and whether it's in most firmware, whether the module is detected automatically, the parameters it needs, and the comparator pages used; bug and finding counts.
2. **Power module documentation checklist**: each thing a reader needs, with `yes` / `no` / `partial` / `n/a` and evidence.
3. **Issues found**, by area: matches driver source, matches sibling pages, template and listings.
4. **Issue summary per file** and **Detailed review**, one row per issue with line, severity, the template check it fails, and suggested fix.
5. Below the tables: stubs for missing sections, firmware questions, questions for the manufacturer (chip, shunt, connector and pinout), who to ask, draft comments to post, and shared pages the change leaves stale.

| Severity | Meaning |
| --- | --- |
| `bug` | Misinforms the reader or blocks them: the wrong `SENS_EN_*` chip, a non-default shunt left unset, "detected automatically" on a controller that doesn't, analog values that don't match the module, a module wired to the wrong kind of power port, a custom cable with no pinout, configuration given only as a link to another autopilot's setup page, an unreachable page |
| `style` | Departs from the template or from the form its siblings share, but what it says is right |
| `minor` | A suggestion the author can decline |
