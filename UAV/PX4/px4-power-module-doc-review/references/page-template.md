# Power module page template

The standard for a power module or power distribution board page under `docs/en/power_module/` or `docs/en/dronecan/`: a skeleton page, then numbered checks.
Every lens cites the check ID (`PM-O3`, `PM-A2`, ...) in a finding's evidence, so the author can look the rule up.

Existing pages vary a lot and all of them predate this template, so it's the standard for new and changed pages, not a reason to report old ones.
Where two or more comparator pages agree on something this template does differently, report the finding and name the comparators below the tables, so the reviewer can judge which should change.

## Page kinds

Three things decide which parts of the template apply; the main agent records them in the power module facts (`shared.md`).

**Single-product or family.**
A *single-product* page describes one module, with its variants (cell range, BEC voltage, connector options).
A *family* page describes several that share a manufacturer and most of their setup (a 6S and a 12S version on different chips, a range of CAN power nodes).
A family page uses the same skeleton plus `## Supported Models`, and says everything the products share once ("Family pages" below).

**Kind.**

| Kind | What PX4 reads | Configured with | Examples |
| --- | --- | --- | --- |
| **Analog** | Voltage and current as analog signals on the flight controller's `POWER` port ADC pins | `BAT1_V_DIV`, `BAT1_A_PER_V` | Holybro PM02, PM06, PM07; CUAV HV PM; Sky-Drones SmartAP PDB |
| **Digital** | An I2C power monitor chip (INA226, INA228, INA238, INA220) on a digital `POWER1`/`POWER2` port | `SENS_EN_<CHIP>`, `<CHIP>_SHUNT`, `<CHIP>_CURRENT` | ARK PAB, Holybro PM02D, Agam DPM01 |
| **DroneCAN** | Battery messages from a CAN node | `UAVCAN_ENABLE`, `UAVCAN_SUB_BAT` | CUAV CAN PMU, Pomegranate Systems |
| **PDB only** | Nothing: no monitor | — | Agam PDB01 |

**Distribution.**
A module that also distributes battery power to ESCs or other loads (a combined power module and PDB: PM07, PM03D, DPM02, DPM04, SmartAP PDB), or has regulated outputs beyond the flight-controller supply (a 12V payload BEC), has the distribution and output content too.

## Skeleton

Sections appear in this order.
A section marked *(if present)* is left out when it doesn't apply; everything else is always present.
The sentences shown are the standard wording: use them as written, with the brackets filled in.

Where to Buy comes before Specifications here, as on most recent power module pages; the other hardware templates put Specifications first ("In common with other hardware pages").

````md
# <Manufacturer> <Model> <Power Module | Power Distribution Board | Power Management Unit>

<Badge type="tip" text="PX4 v1.xx" />                     (only when PM-O2 asks for one)

The [<Manufacturer> <Model>](<product url>) is a <analog | digital | DroneCAN> power module <and power distribution board> for <2S–12S> batteries, rated at <60A> continuous.
It powers the flight controller <with a <5.2V, 3A> supply> and measures battery voltage and current <using a <TI INA228> power monitor | over DroneCAN>.
<What sets it apart: extra BECs, ESC outputs, redundancy.>

<Compatibility note: PM-O8, standard wording below.>

![<Manufacturer> <Model>](../../assets/hardware/power_module/<folder>/<image>.webp)

<Firmware Support note: PM-O9, standard wording below; only when the driver is missing from most boards with digital power ports.>

## Supported Models {#supported_models}                   (family pages)

## Where to Buy {#store}

## Specifications {#specifications}

- **Input voltage:**
- **Continuous current:**
- **Burst current:**                                       (if the manufacturer gives it)
- **Power monitor:**                                       (not PDB only)
- **Shunt resistor:**                                      (digital)
- **Current sensing range:**                               (if the manufacturer gives it)
- **Measurement accuracy:**                                (if the manufacturer gives it)
- **Voltage divider:**, **Amps per volt:**                 (analog, if the manufacturer gives them)
- **Flight controller supply:**                            (unless a PDB with none)
- **Power outputs:**                                      (if present)
- **Power distribution:**                                  (PDB, or a module with load outputs)
- **Connectors:**
- **Wire gauge:**                                          (if the manufacturer gives it)
- **Protection:**                                          (if the manufacturer gives it)
- **Processor:**, **Firmware:**                            (DroneCAN)
- **Operating temperature:**                               (if the manufacturer gives it)
- **Dimensions:**                                          (required for a PDB)
- **Mounting hole spacing:**                              (required for a PDB)
- **Weight:**
- **NDAA compliant:**                                     (if the manufacturer claims it)
- **Origin:**                                             (if the manufacturer states it)

## Package Contents {#package_contents}                   (if present)

## Module Configuration {#module_configuration}           (if the module itself has to be set up)

## Hardware Setup {#hardware_setup}

### Mounting {#mounting}                                  (if present)

### Pinouts {#pinouts}

### Wiring {#wiring}

## Firmware Support {#firmware_support}                   (digital modules)

## PX4 Configuration {#px4_configuration}                 (not PDB only)

## Testing {#testing}                                     (if present)

## Troubleshooting {#troubleshooting}                     (if present)

## Further Information {#further_information}             (if present)
````

### Specification labels

The labels, in order, with when each is expected.
**R** means required for the kinds named: missing is `style` when a manufacturer document gives the value, and a question for the manufacturer when none does (never an invented value).
**G** means include it when the manufacturer gives it: missing is not a finding, but a value the manufacturer gives that the page leaves out is `minor` when it bears on choosing or wiring the module.

| Label | When | Form and notes |
| --- | --- | --- |
| **Input voltage:** | R, all | Cell range and maximum voltage: `2S–12S (50V max)`. A minimum, when the regulator has one (`10–66V`). Same label as the other hardware templates. |
| **Continuous current:** | R, all | `60A`. Say what limits it when the manufacturer does ("limited by the wires and connectors fitted"). |
| **Burst current:** | G | With its duration: `120A (<60s)`. |
| **Power monitor:** | R, not PDB only | The kind and chip: `Analog`, `Digital (I2C), TI INA228`, `DroneCAN`. Deliberately not the board template's **Power monitoring:**, which describes a flight controller's monitoring inputs rather than a monitor chip. |
| **Shunt resistor:** | R, digital | `0.1mΩ` (or `2 × 0.2mΩ in parallel (0.1mΩ)`). It decides `<CHIP>_SHUNT`, so it's required even though few pages give it. |
| **Current sensing range:** | G | The most the monitor measures, when it differs from the rating (`327A`); ties to `<CHIP>_CURRENT`. |
| **Measurement accuracy:** | G | `±0.05V, ±0.1A`. |
| **Voltage divider:**, **Amps per volt:** | G, analog | The module's values (`18.182`, `36.364A/V`); they're required in PX4 Configuration (PM-A5) whether or not they're here. |
| **Flight controller supply:** | R, unless a PDB has no supply | Voltage and current: `5.2V, 3A`. Two independent outputs, when present, say so. |
| **Power outputs:** | G | Regulators beyond the flight-controller supply (BECs, payload rails): one sub-bullet each, `12V BEC, 6A (payload)`; options on request say so. Same label as the board template's **Power outputs:**. |
| **Power distribution:** | R, PDB or a module with load outputs | ESC and load outputs: count and connector (`6 × XT30`, `8 pairs of ESC pads`), and ESC signal pass-through when there is one. |
| **Connectors:** | R, all | Battery side, load side and flight-controller side, each with series and pin count (`Battery: XT60`, `Flight controller: 6-pin Molex CLIK-Mate 2.00mm`), and the cables supplied. |
| **Wire gauge:** | G | `12AWG`, with its own rating if given. |
| **Protection:** | G | Over-current, over-voltage, reverse polarity, fuses. |
| **Processor:**, **Firmware:** | R, DroneCAN | The node's processor and firmware (PX4 node, AP_Periph, vendor), and whether it can be updated. |
| **Operating temperature:** | G | With unit: `-20–100°C`; derating, when given. |
| **Dimensions:** | G; R for a PDB | Unit once at the end: `68 x 50 x 8mm`. |
| **Mounting hole spacing:** | G; R for a PDB | Hole pattern, with the screw size if given: `45 x 45mm, M3`. Same label as the board template, and not "Mounting:", so the pattern isn't read as a second, conflicting board size. |
| **Weight:** | G | `20g`; say what's included when the manufacturer does ("with connectors fitted"). |
| **NDAA compliant:** | G | Only when the manufacturer claims it. Same label as the GNSS and rangefinder templates. |
| **Origin:** | G | A country-of-manufacture statement, as the manufacturer states it: `Made in India`. Not a compliance claim, so never under **NDAA compliant:**. |

A label may carry **grouped sub-bullets** when it has several values (each BEC under **Power outputs:**, each side under **Connectors:**), but the label itself is always one from this list, in the `- **Label:** value` form, colon inside the bold.
A page can add a label the list doesn't have (**Capacitor:**, **Redundancy:**, **Temperature sensor:**) in the same form, in a sensible place.
Group headings that aren't labels (`- **TI INA228 Digital Power Monitor**`, `- **Additional Information**`, `- **Origin**`) are reported once, on the first, with the restructured list written out below the tables, keeping every fact (PM-S1).

### Standard wording

**Compatibility, digital** (PM-O8):

```md
::: info
This is a digital power module: it must be connected to a flight controller power port that supports I2C power monitors, such as the `POWER1` and `POWER2` ports on [Pixhawk 6X](../flight_controller/pixhawk6x.md) <and [<Manufacturer FC>](../flight_controller/<page>.md)>.
It is not compatible with analog power ports.
:::
```

**Compatibility, analog** (PM-O8):

```md
::: info
This is an analog power module: it must be connected to a flight controller power port that reads analog voltage and current, such as the `POWER` port on <[Pixhawk 6C](../flight_controller/pixhawk6c.md)>.
It is not compatible with digital (I2C) power ports, such as the `POWER1` and `POWER2` ports on Pixhawk 6X.
:::
```

**Firmware Support note** (PM-O9), after the hero image, only for a digital module whose driver is missing from most boards with digital power ports (`power-sources.md`, "In firmware"). Same rule and wording as the rangefinder template's R-O6:

```md
::: info
The driver is not included in the firmware for most boards.
See [Firmware Support](#firmware_support) for how to check your board and add it.
:::
```

When the driver is in most of those boards' firmware (INA226 and INA228 are), there is no note: the PX4 Configuration sentence below does the job, as the rangefinder template's R-A9 does.

**Pinouts, analog, standard connector** (PM-N1):

```md
The flight controller connector is a 6-pin JST-GH that follows the [Pixhawk Connector Standard](https://github.com/pixhawk/Pixhawk-Standards/blob/master/DS-009%20Pixhawk%20Connector%20Standard.pdf) for analog power.
```

**Pinouts, table** (PM-N1), from the module's side:

```md
The flight controller connector is a <6-pin Molex CLIK-Mate (2.00mm)>.

| Pin | Signal | Voltage |
| --- | ------ | ------- |
| 1   | VCC    | +5.2V   |
| 2   | VCC    | +5.2V   |
| 3   | SCL    | +3.3V   |
| 4   | SDA    | +3.3V   |
| 5   | GND    | GND     |
| 6   | GND    | GND     |
```

**Firmware Support, digital** (PM-F1):

```md
## Firmware Support {#firmware_support}

The module's <INA228> power monitor is read by the [<ina228>](../modules/modules_driver.md#<ina228>) driver, which is built into firmware by the `CONFIG_DRIVERS_POWER_MONITOR_<INA228>=y` key in the [board configuration](../hardware/porting_guide_config.md).
It is included in the firmware for most flight controllers with digital power ports<, including [<Manufacturer FC>](../flight_controller/<page>.md)>, but not in every build.

To check your board, look for the key in its configuration file, `boards/<vendor>/<board>/default.px4board`, or check whether [SENS_EN_<INA228>](../advanced_config/parameter_reference.md#SENS_EN_<INA228>) is listed in _QGroundControl_ (parameters are only shown for drivers that are in the firmware).

If the driver is missing, add the key to the board's `default.px4board` file, or enable it in [`boardconfig`](../hardware/porting_guide_config.md#px4-menuconfig-setup) under **Drivers > Power monitor**, and then [build and upload the firmware](../dev_setup/building_px4.md).
```

Check "most flight controllers with digital power ports" against the board counts before suggesting it (`power-sources.md`, "In firmware"); when the count doesn't support it, say "some" and name the boards the page cares about.

**PX4 Configuration, digital** (PM-A1 to PM-A4; values from the worksheet):

```md
## PX4 Configuration {#px4_configuration}

To use the module:

1. Set [SENS_EN_<INA228>](../advanced_config/parameter_reference.md#SENS_EN_<INA228>) to `1` (enabled).
   <If [SENS_EN_INA226](../advanced_config/parameter_reference.md#SENS_EN_INA226) is enabled (it is by default on ARK flight controllers), set it to `0`.>
1. <Set [<INA228>_SHUNT](../advanced_config/parameter_reference.md#<INA228>_SHUNT) to `<0.0001>` (the module's <0.1mΩ> shunt).>
1. <If your vehicle can draw more than <327.68>A (the default), set [<INA228>_CURRENT](../advanced_config/parameter_reference.md#<INA228>_CURRENT) to at least the highest current it draws.>
1. Reboot the flight controller.

<On [<FC>](../flight_controller/<page>.md) the module is detected automatically when no `SENS_EN_*` parameter is set, so step 1 is not needed.>

If [SENS_EN_<INA228>](../advanced_config/parameter_reference.md#SENS_EN_<INA228>) is not available in _QGroundControl_ then the driver is not in the firmware: see [Firmware Support](#firmware_support).

Do not set the voltage divider or amps per volt ([BAT1_V_DIV](../advanced_config/parameter_reference.md#BAT1_V_DIV), [BAT1_A_PER_V](../advanced_config/parameter_reference.md#BAT1_A_PER_V)): they are only used by analog power modules.
Then set up the battery itself (number of cells, full and empty voltage) as described in [Battery Estimation Tuning](../config/battery.md).
```

**PX4 Configuration, analog** (PM-A5):

```md
## PX4 Configuration {#px4_configuration}

Set the module's voltage divider and amps per volt in the [Power Setup](../config/battery.md) in _QGroundControl_, or directly:

- [BAT1_V_DIV](../advanced_config/parameter_reference.md#BAT1_V_DIV): `<18.182>`
- [BAT1_A_PER_V](../advanced_config/parameter_reference.md#BAT1_A_PER_V): `<36.364>`

<These are the default values on <Pixhawk 6C>, so no change is needed there.>
Then set up the battery itself as described in [Battery Estimation Tuning](../config/battery.md).
```

**PX4 Configuration, DroneCAN** (PM-A6):

```md
## PX4 Configuration {#px4_configuration}

Enable DroneCAN by setting [UAVCAN_ENABLE](../advanced_config/parameter_reference.md#UAVCAN_ENABLE) to `2` (`Sensors Automatic Config`), and set [UAVCAN_SUB_BAT](../advanced_config/parameter_reference.md#UAVCAN_SUB_BAT) to `<1>` (`<Raw data>`) to subscribe to the module's battery messages, then reboot.

For more information, see [DroneCAN](../dronecan/index.md).
Then set up the battery itself as described in [Battery Estimation Tuning](../config/battery.md).
```

**PDB only**, in place of PX4 Configuration, at the end of the opening (PM-O3):

```md
It has no voltage or current monitor, so it is used together with a separate power module <such as the [<Manufacturer> <Model>](../power_module/<page>.md)>.
```

**Testing** (PM-T1, when present):

```md
Connect a battery and check the voltage and current shown in the _QGroundControl_ battery indicator.
In the [QGroundControl MAVLink Console](../debug/mavlink_shell.md#qgroundcontrol-mavlink-console), `listener battery_status` shows the published values<, and `<ina228> status` shows whether the driver is running>.
```

### In common with other hardware pages

Where a section means the same as one on a flight-controller, rangefinder or GNSS page, it has the same heading and the same anchor as `px4-board-doc-review`'s, `px4-rangefinder-doc-review`'s and `px4-gnss-doc-review`'s templates, so links and readers carry over.
Keep them identical when any of the templates changes.

| Heading | Shared with |
| --- | --- |
| `## Specifications {#specifications}` | All three, with the labels they share: **Input voltage:**, **Dimensions:**, **Weight:**, in the same `- **Label:** value` form; **Power monitor:** as in the board template. This template puts it after Where to Buy, not before. |
| `## Where to Buy {#store}` | All three |
| `## Supported Models {#supported_models}` | Rangefinder and GNSS family pages |
| `## Hardware Setup {#hardware_setup}`, `### Mounting {#mounting}`, `### Pinouts {#pinouts}`, `### Wiring {#wiring}` | Rangefinder and GNSS, with the same levels |
| `## Firmware Support {#firmware_support}` | Rangefinder and GNSS: whether the driver is in a board's firmware, and how to add it |
| `## PX4 Configuration {#px4_configuration}`, `## Testing {#testing}`, `## Troubleshooting {#troubleshooting}`, `## Further Information {#further_information}` | Rangefinder and GNSS; Further Information also the board template. Testing and Further Information are optional here. |
| `## Module Configuration {#module_configuration}` | The rangefinder's `## Sensor Configuration {#sensor_configuration}` and GNSS's `## Receiver Configuration {#receiver_configuration}`, renamed for power modules |
| Version badge, hero image, explicit anchors on every skeleton heading | All three, same form |

## Page-wide checks

| ID | Check | Severity if failed |
| --- | --- | --- |
| PM-P1 | Headings are exactly as in the skeleton, including the explicit anchor. A heading with the right meaning but different words, level or anchor (`## Hardware Specifications`, `## Wiring/Connections`, `## PX4 Setup`, `## Flight Controller Setup`, `## Variants`, `## Features`) is reported with the exact heading as the suggestion. When the suggestion changes a heading's level, say where the headings that follow it go. `## See Also` is PM-I2. | `style` |
| PM-P2 | Sections are in skeleton order. Report the first out-of-order section only. | `minor` |
| PM-P3 | No `TODO`, `TBD` or placeholder text or URL anywhere on the rendered page, and no heading with nothing under it. | `bug` |
| PM-P4 | No leftover HTML comments holding guidance or notes to self. A section holding only a `<!-- placeholder ... -->` stub is reported as the missing content it stands in for. | `style` |
| PM-P5 | Every image is local: `../../assets/hardware/power_module/<folder>/<file>`, the folder named `<manufacturer>_<model>` for one product or `<manufacturer>` for images several of its pages share, the file name lower case. No image loaded from a URL, and no `<img>` tag where Markdown image syntax will do. No doubled slash in the path. Every image has alt text naming what it shows ("Pinout" alone doesn't). Report a new page's folder only, never an existing page's. | `style`; a URL image is `bug` |
| PM-P6 | Every referenced image exists in the PR or the repository (on a local branch, is tracked or staged, not just on disk). | `bug` |
| PM-P7 | Flight-controller port names are in code style and written as printed on the board (`POWER`, `POWER1`, `CAN1`), the same way everywhere on the page. Module pin names in a pinout table stay plain. | `style` |
| PM-P8 | Every skeleton heading on the page has its explicit anchor, as "Anchors" below gives it. | `style` |
| PM-P9 | Adding or changing an anchor on an existing page doesn't break links to it: every link to the old slug elsewhere in `docs/en/` and on the page itself is updated in the same PR. | `bug` per link left broken |
| PM-P10 | Each fact is given the same way everywhere it appears: the kind, chip, cell range and current in the opening, Specifications, PX4 Configuration, the index entry and any flight-controller page that mentions the module agree. | `bug` |
| PM-P11 | Every parameter is named in full and linked to `../advanced_config/parameter_reference.md#<NAME>` where it's first used in each section, and the link text names the same parameter as the anchor. A parameter only in backticks, or bare, is reported once per page listing the lines. | `style`; a link whose text and anchor name different parameters is `bug` |
| PM-P12 | Two pages (or two sections) that show the same image use one shared file, not byte-identical copies. | `minor` |
| PM-P13 | Store and product links carry no search or tracking parameters (`ref=`, `spm=`, `crid=`, `utm_*`): use the product's canonical URL. | `minor` |
| PM-P14 | **File name.** A new page under `docs/en/power_module/` is named `<manufacturer>_<model>.md`: lower case, words joined by underscores, the model as the manufacturer writes it (`holybro_pm02d.md`, `cuav_hv_pm.md`), with no `_power_module`, `_powermodule` or `_pdb` suffix the folder already gives. The suggestion gives the new name and every link to update (`SUMMARY.md`, `power_module/index.md`, any flight-controller page linking it). Don't report an existing page: renaming one breaks links from translations and outside sites. | `style` |
| PM-P15 | **File name.** A new DroneCAN power module page under `docs/en/dronecan/` is named `<manufacturer>_<model>_pmu.md`, so it stands out among the other CAN peripherals there. A new page needs no `<Redirect>` stub in `power_module/`: those exist only for pages that were moved. Don't report an existing page. | `style` |

### Stubs for missing sections

When a skeleton section is missing, the report suggests a stub the author can paste in: the heading with its anchor, then a placeholder comment saying what goes there and pointing at good examples.

```md
## Firmware Support {#firmware_support}

<!-- placeholder
INA228 is in 29 of 136 board configurations: say how to check a board and add CONFIG_DRIVERS_POWER_MONITOR_INA228. Use the standard wording in the template.
Good examples: ../sensor/tfmini.md#firmware_support (rangefinder pattern)
-->
```

- **What goes there**: one or two lines, filled with this module's own values from the facts worksheet wherever the source gives them (chip, Kconfig key, parameter names and values), and naming what only the manufacturer can supply otherwise (shunt, pinout, connector part).
  Where the standard wording above applies, the stub is that wording, filled in, not a placeholder.
- **Good examples**: two or three pages from "Example sections" below, preferring a comparator page when it has a good version of the section. Links are page-relative, and the anchor must exist on that page: check it before citing.
- **Order**: stubs go where the skeleton puts them, one block per run of adjacent missing sections, keyed to the line it goes after.
- **Leave out** a section marked *(if present)* unless the facts show it applies.

#### Example sections

Good current versions of each section, as starting points for the "Good examples" line.
No power module page had every section in the template's form when this skill was written; re-check these occasionally, and replace them with pages written to the template as they appear.

| Section | Examples |
| --- | --- |
| Specifications (digital) | `ark_12s_payload_power_module.md#hardware-specifications` (grouped form) |
| Specifications (mechanical) | `holybro_pm07_pixhawk4_power_module.md#specifications` |
| Compatibility note | `holybro_pm02d.md` (the `::: info` under the opening), `holybro_pm02.md` |
| Pinouts (table form, on a flight-controller page) | `../flight_controller/radiolink_pix6.md`, `../assembly/quick_start_pixhawk4.md` |
| Firmware Support (pattern from another kind) | `../sensor/tfmini.md#firmware_support`, `../sensor/lidar_lite.md#firmware_support` |
| PX4 Configuration (digital) | `ark_12s_pab_power_module.md#px4-setup`, `holybro_pm02d.md#px4-configuration` |
| PX4 Configuration (analog) | `cuav_hv_pm.md`, `sky-drones_smartap-pdb.md#px4-configuration` |
| PX4 Configuration (DroneCAN) | `../dronecan/cuav_can_pmu.md#flight-controller-setup` |

Check each anchor at the base SHA before citing it: these pages use default slugs that change with the heading text.

### Anchors

Skeleton headings carry an explicit anchor, so links to the sections every power module page shares survive rewording and translation.

- **Skeleton headings** use the anchor shown in the skeleton, exactly.
  `{#store}` is an established short form and must not be "corrected".
- **Any other heading** doesn't need an anchor, and a missing one is not a finding.
  An anchor the author does give it is made from its text: lower case, words joined by underscores, punctuation and parenthetical qualifiers dropped.
- **Per-kind sub-sections** (a module sold in analog and digital versions) take the parent's anchor as a prefix: `### Digital {#px4_configuration_digital}`.
- **Separate anchor tags**: an `<a id="..."></a>` on its own line just before a heading is `style`; the suggestion moves the id into the heading as `{#...}`.
- **Unique on the page**: two headings with the same anchor are `bug`.
- **Hyphenated explicit anchors** are `style`: PX4 explicit anchors use underscores.
  Links *to* shared pages use their default hyphenated slugs (`../config/battery.md#current_divider` is explicit; `#voltage-divider` isn't); don't report those.

To find links to an old slug before accepting a changed anchor (PM-P9), search from `docs/en/`: `grep -rn "<page>.md#<old-slug>" --include=*.md .` and `grep -n "](#<old-slug>)" <page>.md`.

## Family pages

| ID | Check | Severity |
| --- | --- | --- |
| PM-M1 | `## Supported Models {#supported_models}` directly after the opening, as one table with a row per product: `Model` (linked), `Kind`, `Cells`, `Continuous current`, `Monitor`, and `Notes`. Variants of one product (connector options, BEC voltages) can be a list instead, under the same heading. | `style` |
| PM-M2 | Every product the page names is in the table, with its own kind, rating and monitor. | `style` |
| PM-M3 | Discontinued products are in a `::: details Discontinued` block after the table, in a table with the same columns. | `style` |
| PM-M4 | **Shared content is written once, and differences are never left implicit.** Where products differ in chip, shunt, wiring, configuration or rating, the page says which product gets which. | `bug` when a reader can't tell which instruction applies to their product |
| PM-M5 | A product that needs a substantially different setup has its own page, linked from the table and listed in `SUMMARY.md`. | `style` |

## Section checks

### Opening

| ID | Check | Severity |
| --- | --- | --- |
| PM-O1 | One H1, `# <Manufacturer> <Model> <Power Module / Power Distribution Board / Power Management Unit>`, the manufacturer and model spelled as the manufacturer's own site writes them. A PDB with no monitor is a "Power Distribution Board", not a "Power Module". Sibling pages from one manufacturer use the same pattern. The `SUMMARY.md` entry may shorten the name but never respell it; every other link uses the full H1 name. | `style` |
| PM-O2 | `<Badge type="tip" text="..." />` directly under the H1, only when the module needs firmware newer than the latest stable release (a new driver, a chip added to `i2c_launcher`, a new board default), naming the first release with it: `main (PX4 vX.Y)` for one not yet released. A module supported by existing firmware gets no badge. | `minor` if missing, `bug` if it names the wrong release |
| PM-O3 | The first paragraph names the manufacturer and model, links the product page, and gives the kind (analog, digital, DroneCAN, PDB), the cell range, the continuous current, and the monitor chip for a digital module. A PDB says it has no monitor and what to pair it with. Marketing claims are kept to what the manufacturer facts back. | `bug` if wrong, `style` if the kind or rating is missing |
| PM-O4 | A hero photo of the module, after the opening paragraph and notes, stored locally (PM-P5). | `style` |
| PM-O5 | A list of features or applications in the opening, when there is one, has a lead-in sentence. | `minor` |
| PM-O6 | A note under the opening when PX4 support has a significant limit the reader must know before buying (a chip PX4 has no driver for, an SMBus mode PX4 doesn't read, a redundant monitor PX4 reads only one of). | `bug` if the page implies support PX4 doesn't have |
| PM-O7 | A discontinued product has ` (Discontinued)` in the H1, `<Badge type="info" text="Discontinued" />` under it, and a `::: warning` saying it's no longer available and, if stock exists, where. | `style` |
| PM-O8 | **Compatibility.** An analog or digital module says, in a `::: info` under the opening, which kind of flight-controller power port it needs and that it doesn't work on the other kind, with an example controller linked (standard wording). A sentence naming only the manufacturer's own flight controller isn't enough: a reader with another controller can't tell whether theirs fits. | `style` if missing; `bug` if it names a port or controller of the wrong kind |
| PM-O9 | **Firmware Support note.** A digital module whose driver is missing from most boards with digital power ports has the standard `::: info` after the hero image, linking `#firmware_support`. Every digital module has the "not available in _QGroundControl_" sentence in PX4 Configuration (standard wording). A top note for a driver most boards include is `minor`: suggest moving it into PX4 Configuration as that sentence. | `style`; `bug` if the driver is missing from most boards and the page reads as though it is always there |
| PM-O10 | When the manufacturer sells the module in variants that change its setup (6S on INA226 and 12S on INA228; HV and LV; connector options), the page says which variant each section documents, and Where to Buy says which to order when the store offers the choice. | `bug` if the page's setup only works for one variant and nothing says so, otherwise `style` |

### Where to Buy {#store}

| ID | Check | Severity |
| --- | --- | --- |
| PM-B1 | A link to where each product can be bought (manufacturer store or resellers), without tracking parameters (PM-P13). A discontinued product says so here instead. | `style`; a placeholder link is `bug` (PM-P3) |

### Specifications {#specifications}

| ID | Check | Severity |
| --- | --- | --- |
| PM-S1 | A list in the `- **Label:** value` form, colon inside the bold, with the labels in "Specification labels" in that order, each one that applies to the kind. Grouped sub-bullets under a label are fine. Group headings that aren't labels, a colon outside the bold, or a flat marketing list (`## Features`) in place of Specifications are one finding on the first line, with the restructured list written out below the tables, keeping every fact. | `style` |
| PM-S2 | Each value matches the manufacturer material the page links. A chip, shunt or connector part no manufacturer document names is left out (`shared.md`, "If it can't be proven, it isn't asserted"). | `bug` |
| PM-S3 | **Required labels** (R in "Specification labels") are present for the kind: missing is `style` when a manufacturer document gives the value, and a question for the manufacturer when none does. **Shunt resistor:** for a digital module is required because PX4 configuration depends on it. | `style` |
| PM-S4 | PX4 prefers no space between a value and its unit symbol (`5V`, not `5 V`, and not `5 Volts`); ranges use an en dash with the unit once (`2S–12S`, `10–60V`), not `~` or a hyphen; cell counts take a capital `S`. All the unit-spacing cases in a file are one finding (`SKILL.md`, "Report"). Dimensions give the unit once, at the end (`68 x 50 x 8mm`). | `style` |
| PM-S5 | A vendor feature PX4 doesn't use (an SMBus smart-battery mode, a configuration app, a temperature sensor no driver publishes) is marked where it's listed, as `(not supported on PX4)` or with a sentence saying what PX4 does instead. | `style` |
| PM-S6 | The current figures say what they are: continuous, burst (with duration), or the monitor's measuring range. A bare "Max current" or "Current: 60A" that the manufacturer gives as one of these is reworded to it. | `style`; `bug` if it presents a burst or sensing figure as the continuous rating |

### Package Contents {#package_contents} (if present)

| ID | Check | Severity |
| --- | --- | --- |
| PM-K1 | A list with a count for each item, matching the manufacturer's. A cable the page warns about (a custom wiring order) is named here and in Pinouts. | `style`; `bug` for an item that belongs to another product |

### Module Configuration {#module_configuration} (if present)

Settings made on the module itself, with the manufacturer's tool, by node parameters, or by updating its firmware.

| ID | Check | Severity |
| --- | --- | --- |
| PM-C1 | For a DroneCAN node: what firmware it runs, how it's updated, and its node parameters (cell count, capacity, calibration) named as the node firmware names them, with a link to [QGC Cannode Parameter Configuration](../dronecan/index.md#qgc-cannode-parameter-configuration); never given as flight-controller parameters. | `bug` if a parameter is attributed to the wrong firmware |
| PM-C2 | For any module: present when the module must be changed from its factory state to work with PX4 (an I2C address jumper, a calibration step, a firmware update). | `bug` if PX4 can't use the module as shipped and the page doesn't say what to change |

### Hardware Setup {#hardware_setup}

| ID | Check | Severity |
| --- | --- | --- |
| PM-H1 | `### Mounting {#mounting}` (if present): hole pattern and spacing for a PDB, heat and airflow when the manufacturer derates, and keeping high-current wiring away from the compass. | `style` |
| PM-N1 | `### Pinouts {#pinouts}`: the flight-controller connector (series and pin count) and its pinout. An analog module on a 6-pin JST-GH in the DS-009 order can say it follows the standard, linked, instead of a table. Anything else (every digital module, since no standard defines the digital pinout) gives a `Pin`, `Signal`, `Voltage` table, or names the flight-controller port it matches pin for pin and links that pinout. A pinout image is accepted alongside the table, not instead of it for a non-standard connector; transcribe it into the suggested table. When the page doesn't name the connector part, ask the manufacturer. | `bug` when a cable has a custom wiring order and no pinout; `style` otherwise |
| PM-N2 | A claim that the connector follows the Pixhawk standard is true pin by pin (`power-sources.md`, "Pixhawk power connector"). | `bug` if not |
| PM-W1 | `### Wiring {#wiring}` says, as steps in order, how to connect the battery, the ESCs or other loads, and the flight controller, naming the flight-controller port (`POWER1`). Two modules for redundancy say which goes to `POWER1` and which to `POWER2`. | `style` if missing, `bug` if wrong |
| PM-W2 | **Supply**: the flight-controller supply voltage is within what the Pixhawk standard and the named controllers accept, and a module whose supply is below 5V or above 5.5V says so. Battery voltage on any pin that reaches the flight controller is called out. | `bug` if it contradicts the manufacturer, `style` if missing |
| PM-W3 | Wires and connectors: when the manufacturer limits the rating by the wires or connectors fitted, the wiring says so, with the gauge needed for the rated current. | `style` |
| PM-W4 | Servo and peripheral power: a module that doesn't power the servo rail, or a PDB whose BEC is meant for it, says which output powers what, and links [Power Supply for Servos and ESCs](../peripherals/pwm_escs_and_servo.md) or the board's servo-rail warning where it applies. | `minor` |

Mounting, Pinouts and Wiring can be one `## Hardware Setup` section with no sub-headings when the whole of it is a few lines, as long as PM-N1 and PM-W1 are covered.

### Firmware Support {#firmware_support} (digital modules)

Needed for every digital module: no INA driver is built for every board.
The values come from the facts worksheet (`power-sources.md`, "In firmware").

| ID | Check | Severity |
| --- | --- | --- |
| PM-F1 | **Digital**: the section exists (standard wording), names the driver with its module-reference link, the key `CONFIG_DRIVERS_POWER_MONITOR_<CHIP>=y`, how to check a board, and how to add it. | `style` if missing; `bug` if the page says every board supports it |
| PM-F2 | **DroneCAN**: the flight controller needs `CONFIG_DRIVERS_UAVCAN=y`, which most boards with CAN ports have; a line in PX4 Configuration is enough, no section. | `minor` |
| PM-F3 | **Analog** and **PDB only**: no section; the analog path is in every build. A section that says otherwise is wrong. | `bug` if it says the module needs a driver it doesn't |

### PX4 Configuration {#px4_configuration}

| ID | Check | Severity |
| --- | --- | --- |
| PM-A1 | **Enable** (digital): `SENS_EN_<CHIP>` for the module's own chip, set to `1`, with reboot; for a family or variants, the right chip for each. On a flight controller whose defaults enable another chip (`SENS_EN_INA226` on ARK controllers), the step to set that one to `0` too. "Detected automatically" only for named controllers whose `rc.board_sensors` runs `i2c_launcher`, for a chip and address it probes (`power-sources.md`, "Detection and start-up"). | `bug` if wrong or missing |
| PM-A2 | **Order**: steps that must be done in order are a numbered list, with a reboot after the `SENS_EN_*` change and after the shunt and current changes (all `reboot_required`). One reboot at the end is enough when every parameter is set first. | `style`; `minor` for a needless extra reboot |
| PM-A3 | **Shunt** (digital): `<CHIP>_SHUNT` set to the module's shunt in ohms whenever it isn't the 0.0005 default; nothing needed when it is. | `bug` if the value is wrong or a non-default shunt is left unset |
| PM-A4 | **Current range** (digital): `<CHIP>_CURRENT` raised when the module's burst rating exceeds the default (164A for INA226 and INA220; 327.68A for INA228 and INA238), within the parameter's maximum. A note about resolution is checked against the driver. | `style` if missing; `bug` if the value is above the parameter's maximum |
| PM-A5 | **Analog**: `BAT1_V_DIV` and `BAT1_A_PER_V` with the module's values, linked, and the link to [Battery Estimation Tuning](../config/battery.md); "no configuration needed" only for named controllers whose defaults match. A digital or DroneCAN page says these are not used (digital standard wording). | `bug` if the values are wrong, or a digital page says to set them; `style` if missing |
| PM-A6 | **DroneCAN**: `UAVCAN_ENABLE` with a value that enables sensors, `UAVCAN_SUB_BAT` with the value for the node's messages (it's off by default), reboot, and the link to [DroneCAN](../dronecan/index.md). | `bug` if `UAVCAN_SUB_BAT` is missing or wrong |
| PM-A7 | **Battery setup**: a link to [Battery Estimation Tuning](../config/battery.md) for cell count, full and empty voltage, rather than repeating it. A second module says which `BATn_*` set it uses. | `style` |
| PM-A8 | The configuration is on the page. A link to the manufacturer's setup page is fine as further reading, but never in place of the PX4 steps; a setup page written for another autopilot (`BATT_MONITOR`) is never the PX4 configuration. | `bug` if the page's only configuration is a link |
| PM-A9 | A module with more than one kind (sold as analog and digital) has one `###` sub-section per kind, in the same order as under Wiring. | `style` |

### Testing {#testing} (if present)

| ID | Check | Severity |
| --- | --- | --- |
| PM-T1 | Says how to confirm the module works: the _QGroundControl_ battery indicator, `listener battery_status`, `<chip> status`. | `minor` |
| PM-T2 | Every command, option and topic named exists (`power-sources.md`, "Lookup table"). | `bug` |

### Troubleshooting {#troubleshooting} (if present)

| ID | Check | Severity |
| --- | --- | --- |
| PM-X1 | One `###` per problem, named for the symptom ("No battery reading", "Current reads high"). Commands and parameters named exist. | `bug` if a command or parameter doesn't exist |

### Further Information {#further_information} (if present)

Optional: present only when there is more than the product link already in the opening and Where to Buy.

| ID | Check | Severity |
| --- | --- | --- |
| PM-I1 | Links the manufacturer's current manual, datasheet or setup page, each labelled for what it is. | `style`; `bug` if the link is dead |
| PM-I2 | A `## See Also` or `## Further Information` holding only the manufacturer's home page or the product link the page already has is removed; one holding real material is renamed `## Further Information {#further_information}`. | `style` |
| PM-I3 | Every link labelled as instructions ("Setup guide", "Wiring") leads to that content, not to a page whose document lacks it. | `style` |

## Listings

Where a power module page has to be listed; `completeness.md` applies these.

| ID | Check | Severity |
| --- | --- | --- |
| PM-L1 | An entry in `docs/en/SUMMARY.md` under `[Power Modules/PDB](power_module/index.md)`, linking the page with the H1's manufacturer and model, never respelt, followed by `PM` for a power module (including one that also distributes power) or `PDB` for a PDB with no monitor, in place of the H1's "Power Module" or "Power Distribution Board". A digital module adds `(digital)`; an analog one has no qualifier: `Agam DPM01 PM (digital)`, `Agam PDB01 PDB`. A DroneCAN module keeps the name it has (`CUAV CAN PMU`). Listed in alphabetical order by manufacturer and then model among the current products, `dronecan/` pages included. A discontinued product has a `✘ ` prefix and sits after the current ones. | `bug` if missing, `style` for form or order |
| PM-L2 | An entry in `docs/en/power_module/index.md` in the group for its kind: "Analog voltage and current power modules", "Digital (I2C) voltage and current power modules", "Power distribution boards (no power monitor)", or "DroneCAN power modules", with the full H1 name as link text. | `bug` if missing, `style` for form |
| PM-L3 | The entry is in alphabetical order by manufacturer and model within its group, and the group matches the kind (a digital module isn't under Analog). | `style`; `bug` for the wrong group |
| PM-L4 | A DroneCAN module is listed under "Power monitors" in [Supported Hardware](../dronecan/index.md#supported-hardware) in `docs/en/dronecan/index.md`. | `style` |
| PM-L5 | A flight-controller page that lists compatible power modules (often the manufacturer's own controller) links the new page with its full name, when the PR changes that page or the module is the controller's recommended one. | `minor` |
