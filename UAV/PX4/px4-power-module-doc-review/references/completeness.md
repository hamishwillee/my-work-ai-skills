# Lens: completeness

Does the PR contain everything a reader needs to choose, buy, wire, configure and check this module, and can they find the page?

This lens applies `page-template.md` in full for *presence and form*: every page-wide check (PM-P1 to PM-P15), the family-page checks' form half, every section check's "missing" case, and the listing checks (PM-L1 to PM-L5).
Whether present content is *correct* is `source-consistency.md`'s job; where a check has both halves, raise only the missing or malformed half here.
Cite the check ID in each finding's evidence.

Presence, not wording.
When a shared step is on the page but worded differently from the template's standard sentence (the compatibility note, the enable step, a listing's form), leave it to `sibling-comparison.md`, which compares wording against the template and the comparators together.
Report it here only when the step or the section is absent, or a heading or anchor is wrong.

Use the power module facts to decide what applies: the kind decides which Pinouts, Firmware Support and PX4 Configuration content is required and which specification labels are R; distribution decides whether **Power distribution:**, **Dimensions:** and **Mounting:** are required; the node firmware decides what Module Configuration covers; and the page kind decides whether the family checks run.

## Documentation checklist

The checklist is the summary a reviewer reads first: can a reader get from the box to a working, correctly reading module with this page?
Every item gets a status in the report's **Power module documentation checklist**: `yes`, `no`, `partial`, or `n/a`, with the evidence (file and line, or what was searched).
A `no` or `partial` also becomes a finding, at the severity given.

| Item | How to check | Missing is |
| --- | --- | --- |
| **Page exists** | A page under `docs/en/power_module/` (or `docs/en/dronecan/` for DroneCAN) for the product | `bug` |
| **Reachable from navigation** (PM-L1) | An entry in `docs/en/SUMMARY.md` under `Power Modules/PDB` | `bug` |
| **Listed in the index** (PM-L2) | An entry in the right group of `power_module/index.md` | `bug` |
| **PX4 version badge** (PM-O2) | `<Badge>` below the H1, when the template asks for one | `minor` |
| **Hero image** (PM-O4) | A photo of the module near the top, stored locally | `style` |
| **What it is** (PM-O3) | Opening gives manufacturer, model, kind, cell range, continuous current, and chip for a digital module | `style` |
| **Compatibility** (PM-O8) | `n/a` for DroneCAN and PDB only; otherwise which kind of power port it needs | `style` |
| **Where to buy** (PM-B1) | A real purchase or product link | `style`; `bug` for a placeholder |
| **Specifications** (PM-S1, PM-S3) | The list, with every R label for the kind | `style` |
| **Shunt stated** (PM-S3) | `n/a` unless digital; the shunt value in Specifications | `style` |
| **Pinouts** (PM-N1) | The FC-side connector and its pinout, or the DS-009 sentence for a standard analog connector | `bug` for a custom cable order with no pinout; `style` otherwise |
| **Wiring** (PM-W1) | Battery, loads and flight-controller port, in order | `style` |
| **Firmware support** (PM-F1) | `n/a` unless digital; the section with the Kconfig key and how to check a board | `style` |
| **Enable** (PM-A1) | `n/a` unless digital; `SENS_EN_<CHIP>`, or a correct statement that the named controller detects the module | `bug` |
| **Shunt and current range** (PM-A3, PM-A4) | `n/a` unless digital; `<CHIP>_SHUNT` when the shunt isn't the default, `<CHIP>_CURRENT` when the rating exceeds the default | `bug` for the shunt, `style` for the range |
| **Analog scaling** (PM-A5) | `n/a` unless analog; `BAT1_V_DIV` and `BAT1_A_PER_V` with values | `style` |
| **DroneCAN setup** (PM-A6) | `n/a` unless DroneCAN; `UAVCAN_ENABLE` and `UAVCAN_SUB_BAT` | `bug` |
| **Battery setup link** (PM-A7) | `n/a` for PDB only; a link to `config/battery.md` | `style` |
| **Variant stated** (PM-O10) | `n/a` unless the manufacturer facts show variants that change the setup | `style` or `bug`, per the check |
| **No leftovers** (PM-P3, PM-P4) | No `TODO`, placeholder URL, empty section, or guidance comment | `bug` if visible on the rendered page, `style` if in a comment |
| **Images resolve** (PM-P5, PM-P6) | Every referenced image exists, under `docs/assets/hardware/power_module/`; on a local branch, is tracked or staged | `bug` |
| **Family table** (PM-M1) | `n/a` for a single-product page | `style` |

A PR that changes an existing page rather than adding one skips the first three rows.
Testing and Further Information are optional and aren't checklist rows; check their content when they're present.

Every other template check (headings, anchors, order, file name, the remaining section checks) is reported as an ordinary finding, not a checklist row.

A section that holds only a `<!-- placeholder ... -->` stub counts as missing, for the checklist and for findings.
For every missing skeleton section, return a stub as `page-template.md` ("Stubs for missing sections") describes, keyed to the line it goes after, so the report can offer it.
Where the worksheet or the manufacturer facts hold the content (the chip, the Kconfig key, the parameter values, a pinout transcribed from an image), write the suggested text out in full instead of a placeholder, using the template's standard wording; a stub never contains a value neither of them proves (`shared.md`, "If it can't be proven, it isn't asserted").

## Family pages

Apply PM-M1 to PM-M5 for form: the table is there, has the columns, discontinued products are folded away, product-specific steps name their product.

## Listings

- **`SUMMARY.md`** (PM-L1): the entry exists, under `Power Modules/PDB`, in order, with the sidebar name PM-L1 sets: manufacturer and model as the H1 spells them, then `PM` or `PDB`, and `(digital)` for a digital module (`Agam DPM01 PM (digital)`, `Agam PDB01 PDB`).
- **`power_module/index.md`** (PM-L2, PM-L3): an entry in the group for the kind, its link resolving, in order.
- **`dronecan/index.md`** (PM-L4), for a DroneCAN module.
- **Flight-controller pages** (PM-L5), when the PR changes one to mention the module.

Whether a listing's facts match the page and source is `source-consistency.md`'s (PM-P10).

## Release notes

A new power monitor driver, or a chip added to `i2c_launcher`, is normally mentioned in `docs/en/releases/main.md`; a new module page that needs no new firmware is not.
A missing entry for a firmware change is `minor`, with the line to add as the suggestion.
Check the newest release notes for the section and form in use before suggesting one.

## Anchoring findings

A missing item anchors to where it would go: the heading it belongs under, the line in `SUMMARY.md` or `power_module/index.md` where the entry would sit alphabetically, or line 1 of the page for a page-level gap.

## What this lens doesn't cover

Whether present content is correct (`source-consistency.md`), whether it matches its siblings (`sibling-comparison.md`), and prose (`px4-doc-review`).
