# Lens: sibling comparison

Does the page read like the pages of the modules it's most like?

Modules of the same kind are set up the same way, so their pages share sentences: which port the module goes on, how to enable a digital monitor, what to do about the shunt, how to enable DroneCAN battery messages, where battery setup is described.
A new page that words a shared step differently, or drops one every sibling has, is either a gap or a copy that went wrong.
Power module pages are usually written by copying a sibling, often one from another manufacturer (the Agam DPM04 page copies the ARK page's grouped specifications), and copies carry over product names, chips, shunt values and steps that don't apply.
This lens finds both.

## Choosing comparator pages

The main agent picks these in Scope and passes them to every lens; if you're given none, pick them yourself by these rules and say which you used.
`power-sources.md` ("Modules and their pages") is the starting map.

1. **Kind and chip siblings.**
   Pages for modules of the same kind (analog, digital, DroneCAN, PDB only) and, for digital, the same chip, since together they decide the wiring and configuration text.
   For digital, prefer one with the same shunt situation (a non-default shunt that must be set, or the default).
2. **Distribution siblings.**
   For a combined power module and PDB, other combined boards; for a PDB with no monitor, other PDB pages.
3. **Manufacturer siblings.**
   Other pages by the same manufacturer, for naming and for text the products share, and to catch a page copied from one of them.
   Several pages from one manufacturer in one PR are compared with each other, as "Pages that should match" below.
4. **Recent pages.**
   Prefer the most recently added or rewritten: `git log --diff-filter=A --format='%h %ad' --date=short -- docs/en/power_module/<page>.md`, skipping commits that add many pages at once.

Use two to four comparators in all, favouring kind and chip siblings.
Many existing power module pages are incomplete, so prefer the exemplars in `power-sources.md` where they fit, and never use a page as a comparator for a section where it's known to be wrong.
List them, with the reason each was chosen, in your return, so the report can name them.

## What to compare

### Shared steps

For each step the page shares with its kind siblings, compare the wording with the template's standard sentence (`page-template.md`, "Standard wording") and with the comparators.

| Step | Kind | Standard form |
| --- | --- | --- |
| Compatibility | analog, digital | A `::: info` under the opening: which kind of power port, an example controller, and that the other kind won't work |
| Firmware Support pointer | digital | The "not available in _QGroundControl_" sentence in PX4 Configuration, linking `#firmware_support`; a top `::: info` only when the driver is missing from most boards (PM-O9) |
| Enable | digital | Set [SENS_EN_<CHIP>](../advanced_config/parameter_reference.md#SENS_EN_<CHIP>) to `1`, disabling any other `SENS_EN_*` the controller enables, numbered, with reboot |
| Shunt and current | digital | [<CHIP>_SHUNT](../advanced_config/parameter_reference.md#<CHIP>_SHUNT) to the module's shunt in ohms, [<CHIP>_CURRENT](../advanced_config/parameter_reference.md#<CHIP>_CURRENT) when the rating exceeds the default |
| Analog scaling not used | digital, DroneCAN | Don't set `BAT1_V_DIV`/`BAT1_A_PER_V`, linked |
| Scaling values | analog | `BAT1_V_DIV`, `BAT1_A_PER_V` with values, linked, and the QGC Power Setup |
| Enabling DroneCAN | DroneCAN | `UAVCAN_ENABLE` `2`, `UAVCAN_SUB_BAT` with its value, reboot, link to [DroneCAN](../dronecan/index.md) |
| Battery setup | all but PDB | A link to [Battery Estimation Tuning](../config/battery.md) |
| Pinout | all | The DS-009 sentence for a standard analog connector; a `Pin`, `Signal`, `Voltage` table otherwise |

This lens owns how a shared step is *worded*; whether the step is *there* is `completeness.md`'s.

- The page words a shared step differently from the template and from two agreeing comparators: `style`, with the standard sentence as the suggestion.
- The page leaves a shared step out altogether: not yours when the template has a check for it, which is every row above.
  Report a missing step only when two comparators have it and the template has nothing for it.
- Two comparators agree with each other and differ from the template: report against the template and note the comparators below the tables.
- The same step written as a numbered list on one sibling and as bullets on another: the template's numbered form (PM-A2).

### Copied text that's no longer true

A paragraph that matches a sibling's word for word is fine where the two modules behave the same, and a likely mistake where they don't.
For each such paragraph, check its claims against *this* module's facts: the product name, the chip (`SENS_EN_INA238` copied onto an INA228 page), the shunt value (`0.0001` copied onto a 0.5mΩ module), the "disable INA226" step (copied from an ARK page where it's needed onto a page whose controllers don't need it), the cell range, the links, the hero image, the package contents.

- A sibling's product name left in the text, alt text, package contents or links (a PM03D page listing "1x PM06 board") is `bug`.
- A copied parameter value or chip the power module facts contradict is `bug`.
- A copied figure, image or link that belongs to the sibling is `bug`.

### Pages that should match

Pages for near-identical products from one manufacturer (a 6S and a 12S version, a module and its Pro version, a PM and a PM+PDB built on the same monitor) should say the same thing outside the facts that differ.

- Diff the pages.
  Every difference should be a fact that genuinely differs (chip, shunt, rating, connectors, URL).
- A difference that isn't one (a title pattern, a section one has and the other lacks, a step worded two ways, parameters linked on one and in backticks on the other, a compatibility sentence on three pages and not the other two) is `style` on the page under review.
- A place where the pages are the same but the products differ is the copied-text case above.
- Byte-identical image files used by several pages should be one shared file (PM-P12).

### Discontinued products

Compare with the other discontinued pages for the form in `page-template.md` (PM-O7, PM-L1): H1 suffix, badge, warning, `✘` prefix in `SUMMARY.md`.

- A product marked discontinued in one of those places and not the others is `style`; marked discontinued on its page but listed as current in `power_module/index.md`, or the reverse, is `bug`.

### Listing form

- The `power_module/index.md` entry has the same form as its neighbours: link text from the H1.
  The `SUMMARY.md` entry follows PM-L1 (`<Manufacturer> <Model> PM (digital)`, `<Manufacturer> <Model> PDB`), not its neighbours: most older entries predate the rule, so they are not precedent. Report an older entry only when its own page is under review.
- An entry written differently from every neighbour is `style`.

### Naming

- The product and manufacturer are named the same way in the H1, `SUMMARY.md`, `power_module/index.md`, flight-controller pages and the page body, and the way the manufacturer names them (`Holybro`, `Sky-Drones`, `CUAV`, not `CAUV`).
- Chips are named as their manufacturer names them (`TI INA228`, not `INA-228`).
- A new page's file name follows `page-template.md` PM-P14 or PM-P15; that's `completeness.md`'s check, so don't report it twice.

### Section set

`completeness.md` checks the section set against `page-template.md`; don't repeat those findings.
This lens adds what the template can't know: a section two or more comparators have that the template doesn't is `minor`, noted for the reviewer.
Don't report a difference on which comparators disagree among themselves.

## What this lens doesn't cover

- Whether the page's claims match the source, except through the copied-text comparison above: that's `source-consistency.md`.
- Whether the page has every section and listing: that's `completeness.md`.
- Prose quality: that's `px4-doc-review`.
