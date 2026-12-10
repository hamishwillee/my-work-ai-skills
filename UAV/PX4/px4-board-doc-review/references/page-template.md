# Flight-controller page template

The standard for a board page under `docs/en/flight_controller/`: a skeleton page, then numbered checks.
Every lens cites the check ID (`T-RC3`, `T-PWM2`, ...) in a finding's evidence, so the author can look the rule up.

Existing pages vary a lot and many predate this template, so it's the standard for new and changed pages, not a reason to report old ones.
Where two or more comparator pages in the same support category agree on something this template does differently, report the finding and name the comparators below the tables, so the reviewer can judge which should change.

## Skeleton

Sections appear in this order.
A section marked *(if present)* is left out when the board doesn't have the feature; everything else is always present.

````md
# <Manufacturer> <Product>

<Badge type="tip" text="PX4 v1.xx" />

::: warning
PX4 does not manufacture this (or any) autopilot.
Contact the [manufacturer](<manufacturer url>) for hardware support or compliance issues.
:::

The [<Product>](<product url>) is <what it is>, manufactured by <Manufacturer>.
It is based on the [<reference design>](<standard url>) <if any>, and <what distinguishes it>.

![<Product>](../../assets/flight_controller/<page-stem>/<image>.webp)

<support-category note: see sibling-comparison.md, "Category-specific content">

## Specifications {#specifications}

### Processor {#processor}

### Sensors {#sensors}

### Interfaces {#interfaces}

### Electrical Data {#electrical_data}

### Mechanical Data {#mechanical_data}

## Where to Buy {#store}

## Pinouts {#pinouts}

## Power {#power}

## Voltage Ratings {#voltage_ratings}

## PWM Outputs {#pwm_outputs}

## Ethernet {#ethernet}                      (if present)

## SD Card (Optional) {#sd_card}             (if present)

## Serial Port Mapping {#serial_port_mapping}

## Assembly {#assembly}

<link to the quick-start guide, when one exists>

### Wiring Diagram {#wiring_diagram}           (if present)

### Radio Control {#radio_control}

### GPS & Compass {#gps_compass}

### Telemetry Radios (Optional) {#telemetry}

### CAN {#can}                            (if present)

### OSD {#osd}                            (if present)

## PX4 Bootloader Update {#bootloader}       (if present)

## Building Firmware {#building_firmware}

## Debug Port {#debug_port}

## Further Information {#further_information}
````

### Accepted extra sections

These aren't in the skeleton, but a page that has them isn't reported for it, and their headings need no anchor:

- `## Secure Boot`, after Building Firmware, for a board with `secureboot.px4board` and `bootloader_secureboot.px4board`. It names both build targets and links [Bootloader Secure Boot](../advanced_config/bootloader_secure_boot.md).
- `## Block Diagram {#block_diagram}`, after Pinouts, holding the block diagram or schematic that meets T-P8 when it isn't in another section.
- `## PX4 Configuration`, after Assembly, for settings a user must change on this board but not on others (a table of linked parameters and what to set). A setting every user of the board needs belongs in `rc.board_defaults` instead, so ask whether the firmware can set it before accepting the row. A setting tied to one peripheral goes in that peripheral's Assembly sub-section (`SYS_HAS_MAG` for an external compass goes in GPS & Compass).
- `## Peripherals`, before Further Information, listing the manufacturer's own add-on hardware. A link to another manufacturer's store in it is `minor` (`sibling-comparison.md`, "Shared-design facts").

## Page-wide checks

| ID | Check | Severity if failed |
| --- | --- | --- |
| T-P1 | Headings are exactly as in the skeleton, including the explicit anchor. A heading with the right meaning but different words, level, or anchor is reported with the exact heading as the suggestion. When the suggestion changes a heading's level, check the headings that follow it: promoting a `###` to `##` re-parents every `###` after it (up to the next `##`) under the promoted section, so the suggestion says where each of those goes, usually moved above the promoted section to stay with its old parent. | `style` |
| T-P2 | Sections are in skeleton order. Report the first out-of-order section only, not every section after it. | `minor` |
| T-P3 | No `TODO`, `TBD`, or placeholder text (`<Product>`, `xxx`) anywhere on the rendered page. | `bug` |
| T-P4 | No leftover HTML comments holding guidance, checklists, or raw data (`<!-- ... -->`). A section holding only a `<!-- placeholder ... -->` stub ("Stubs for missing sections" below) isn't a T-P4 finding: it's reported as the missing content it stands in for, at that check's severity. | `style` |
| T-P5 | Every image is local: `../../assets/flight_controller/<page-stem>/<file>`, the folder named after the page's file stem, the file name lower case with underscores. No image loaded from a URL. | `style`; a URL image is `bug` (external images break and aren't translated) |
| T-P6 | Every referenced image exists in the PR or the repository. | `bug` |
| T-P7 | Port, connector and solder-pad names are written as printed on the board, and the same way everywhere on the page: in code style (`TELEM1`, `RC IN`, `T4`/`R4`, `M1`–`M4`, `CAN1`), including in tables and when telling the reader what to plug in. A peripheral name (`I2C2`, `CAN1`, `UART4`) is a label only when it is printed on the board as a port or connector name, as it is on many Pixhawk-style boards; check the board photo or pinout. Otherwise it's a peripheral and stays plain. MCU pins (PB8), timers (TIM2) and connector pin positions ("pin 3") are never labels and stay plain. Don't flag a page for using backticks rather than bold for a connector label. | `style` |
| T-P8 | A block diagram or schematic of the main components (sensors, power supply) is on the page or linked from it (board support guide, step 5). | `bug` |
| T-P9 | Every skeleton heading on the page has its explicit anchor, as "Anchors" below gives it. A heading that isn't in the skeleton needs no anchor, so don't report one for lacking it. | `style` |
| T-P10 | Adding or changing an anchor on an existing page doesn't break links to it: every link to the old slug (`<page>.md#<old-slug>` elsewhere in `docs/en/`, and `#<old-slug>` on the page itself) is updated in the same PR. | `bug` per link left broken |
| T-P11 | A claim that a variant build changes (`board-sources.md`, "Variant builds") is scoped to the default build ("The default firmware is built with PX4IO support ..."), and a feature whose driver PX4 has but this board doesn't build is "not supported by the default firmware", not "not supported". | `style` |
| T-P12 | No `## Supported Platforms / Airframes` section (or a similar list of the vehicle types the board supports). PX4 runs every frame type in the [Airframe Reference](../airframes/airframe_reference.md) on any flight controller with enough outputs, so the section says nothing about this board: suggest removing it. A real limit the board has (too few outputs for a frame type) belongs in the section it affects, such as PWM Outputs. | `minor` |

### Stubs for missing sections

When a skeleton section is missing, the report suggests a stub the author can paste in: the heading with its anchor, then a placeholder comment saying what goes there and pointing at good examples.

```md
## PWM Outputs {#pwm_outputs}

<!-- placeholder
16 outputs: 8 IO (MAIN) and 8 FMU (AUX). DShot and bidirectional DShot on AUX 1-6, not 7-8. Groups: AUX 1-4 (Timer5), 5-6 (Timer4), 7-8 (Timer12). Same protocol and rate within a group.
Good examples: nwblue_pro-h757.md#pwm-outputs, amovlab_flycore.md#pwm_outputs, ark_v6xrt.md#pwm_outputs
-->
```

- **What goes there**: one or two lines, filled with this board's own values from the board facts worksheet wherever the source gives them (output counts, DShot outputs, port labels, default configuration), and naming what only the manufacturer can supply otherwise (voltage ratings, dimensions, connector pinouts).
- **Good examples**: two or three pages from "Example sections" below, preferring a reference-design or support-category sibling when it has a good version of the section. Links are page-relative (`ark_v6xrt.md#pwm_outputs`), and the anchor must exist on that page: an explicit `{#anchor}`, or the heading's generated slug (`#voltage-ratings`). Check it before citing.
- **Order**: stubs go where the skeleton puts them, so a page with several gaps gets one block per run of adjacent missing sections, keyed to the line it goes after.
- **Leave out** a section marked *(if present)* when the board source doesn't settle whether the board has the feature; say why below the tables instead.

A page that already holds a stub is reviewed as if the section were missing (T-P4), until the author replaces the placeholder with content.

#### Example sections

Good current versions of each section, as starting points for the "Good examples" line.
Re-check them occasionally: pages get rewritten.

| Section | Examples |
| --- | --- |
| Specifications (all sub-sections) | `ark_v6x.md#specifications` (the model form), `cuav_pixhawk_v6x.md#interfaces`, `pixhawk6x.md#electrical-data`, `pixhawk6x.md#mechanical-data` |
| Where to Buy | `ark_v6x.md#store`, `ark_v6xrt.md#store`, `cuav_pixhawk_v6x.md#store` |
| Pinouts | `ark_v6x.md#pinouts`, `amovlab_flycore.md#pinouts`, `radiolink_pix6.md#pinouts`, `cuav_pixhawk_v6x.md#pinouts` |
| Power | `ark_v6x.md#power` |
| Voltage Ratings | `ark_v6x.md#voltage_ratings`, `cuav_pixhawk_v6x.md#voltage-ratings`, `agam_v6xrt.md#voltage_ratings` |
| PWM Outputs | `ark_v6x.md#pwm_outputs`, `nwblue_pro-h757.md#pwm-outputs`, `amovlab_flycore.md#pwm_outputs`; `ark_v6xrt.md#pwm_outputs` and `agam_v6xrt.md#pwm_outputs` for an i.MX RT board with no timer groups, the second with no PX4IO |
| Ethernet | `ark_v6x.md#ethernet`, `siyi-unifc-6-pico.md#ethernet` |
| SD Card | `ark_v6x.md#sd_card` |
| Serial Port Mapping | `ark_v6x.md#serial_port_mapping` |
| Radio Control | `ark_v6x.md#radio_control` (with and without a PX4IO), `ark_v6xrt.md#radio_control`, `agam_v6xrt.md#radio_control` (FMU only, nothing enabled by default) |
| GPS & Compass | `ark_v6x.md#gps_compass`, `ark_v6xrt.md#gps_compass`, `amovlab_flycore.md#gps_compass` |
| Telemetry Radios | `ark_v6x.md#telemetry`, `amovlab_flycore.md#telemetry` |
| CAN | `ark_v6x.md#can` |
| PX4 Bootloader Update | `agam_megh7.md#bootloader` (once PX4-Autopilot#28757 merges) |
| Building Firmware | `ark_v6x.md#building_firmware` |
| Debug Port | `agam_v6xrt.md#debug_port`, `ark_v6xrt.md#debug_port`, `ark_v6x.md#debug_port`, `cuav_pixhawk_v6x.md#debug_port` |

### Anchors

Skeleton headings carry an explicit anchor, so links to the sections every board page shares survive rewording and translation.

- **Skeleton headings** use the anchor shown in the skeleton, exactly.
  Several are established short forms that differ from the heading text (`{#store}`, `{#telemetry}`, `{#gps_compass}`, `{#bootloader}`) and must not be "corrected".
- **Any other heading** (an extra section such as `## Peripherals` or `### GPS2 Port`, or a per-connector pinout heading) doesn't need an anchor, and a missing one is not a finding.
  An anchor the author does give it is made from its text: lower case, words joined by underscores, `&` and punctuation dropped, parenthetical qualifiers such as `(Optional)` dropped.
- **Separate anchor tags**: an `<a id="..."></a>` on its own line just before a heading, on any heading, skeleton or not, is `style`.
  The suggestion moves the id into the heading as `{#...}`, keeping the same id so links to it still work (`<a id="bootloader"></a>` + `## PX4 Bootloader Update` → `## PX4 Bootloader Update {#bootloader}`).
  An `<a id>` that isn't attached to a heading (one marking a table or a paragraph) stays.
  For example `## Peripherals {#peripherals}`, `### GPS2 Port {#gps2_port}`, `### Power & Safety {#power_safety}`.
- **Unique on the page**: two headings with the same anchor are `bug` (the second can't be linked).
  Repeated sub-headings under different sections (for example `### Pinout` under each baseboard) take a prefix from their parent: `{#v2a_pinout}`, `{#mini_pinout}`.
- **Hyphenated anchors** (`{#processors-sensors}`) are `style`: PX4 anchors use underscores.

To find links to an old slug before accepting a changed anchor (T-P10), search from `docs/en/`: `grep -rn "<page>.md#<old-slug>" --include=*.md .` and `grep -n "](#<old-slug>)" <page>.md`.
The old slug of a heading with no explicit anchor is its text, lower case, with spaces as hyphens and punctuation dropped (`Serial Port Mapping` → `serial-port-mapping`).

## Section checks

### Opening

| ID | Check | Severity |
| --- | --- | --- |
| T-O1 | One H1, `# <Manufacturer> <Product>`, with the product's full name. The `SUMMARY.md` and `_sidebar.md` entries may shorten it (`Allocortech Atlas` for `# Allocortech Atlas Flight Computer`); every other link to the page (the category page, release notes, other pages) uses the full H1 text. Don't report a shorter SUMMARY entry: SUMMARY drives the sidebar, which is short of space, and search indexes the H1 as well, so the full name is still found. The product name is spelled as the manufacturer spells it on its own product page, docs and store heading, with the same spacing, hyphens and case. The H1 and every listing (SUMMARY, `_sidebar.md`, the category page, release notes) use that spelling: a listing may drop words but never respell the name. For example, `MicoAir743-Lite`, not `MicoAir H743 Lite`, which appears only in the store's long product description. Check the manufacturer's site when the page and its listings disagree, or differ from it. | `style` |
| T-O2 | `<Badge type="tip" text="..." />` directly under the H1, naming the first PX4 release with the board. For a board added on `main`, use the form the newest `main` pages use (`grep -rho '<Badge type="tip" text="[^"]*"' docs/en/flight_controller/`). | `style` |
| T-O3 | The manufacturer warning, word for word as in the skeleton, linking the manufacturer's own site. | `style`; a link to someone other than the manufacturer is `bug` |
| T-O4 | The support-category note for the category the board is listed in (`sibling-comparison.md`), placed at the end of the opening section: after the description and hero image, before the first `##` heading (the order used on 35 of the 45 manufacturer-supported pages in September 2026). | `bug` if it names another category, `style` if missing |
| T-O5 | The description names the manufacturer, links the product page, and names and links the reference design when there is one. | `style` |
| T-O6 | A hero photo of the board. | `style` |

### Specifications {#specifications}

| ID | Check | Severity |
| --- | --- | --- |
| T-S1 | `### Processor {#processor}`: **Main FMU processor:** the part, linked to its manufacturer page, with core, clock and RAM (`board-sources.md`, "Processors"), and any core PX4 doesn't use. **Code store:** only when code doesn't run from internal flash (say where it runs from and how much PX4 uses). **IO processor:** when there's a PX4IO, and "on carriers that fit one" when that depends on the carrier. | `bug` if wrong, `style` if missing |
| T-S2 | `### Sensors {#sensors}`: **IMU:**, **Barometer:**, **Magnetometer:**, each a comma-separated list of parts linked to their manufacturer pages with the bus in parentheses (`(SPI1)`, `(I2C2)`); **Heater:** when fitted, with how it's controlled. A sensor that differs by hardware revision says which revision. | `bug` if wrong, `style` if missing |
| T-S3 | `### Interfaces {#interfaces}`, in this order, each the board has: **PWM outputs:** (FMU count, plus IO count); **Serial ports:** (count, then the port labels in backticks); **I2C buses:** (count, which are internal); **SPI buses:** (count, and any external bus with its chip selects and data-ready lines); **CAN buses:** (count enabled, and any pinned out but unused); **Ethernet:** (speed); **Bluetooth:** (the onboard module and the port it's on, when fitted); **USB:**; **RC input:**; **Parameter storage:** (FRAM, EEPROM or flash, with part); **SD card:** (slot type, or none). | `bug` if a count is wrong, `style` if missing |
| T-S4 | `### Electrical Data {#electrical_data}`: **Input voltage:**, **Current draw:** (with the heater's share when there's a heater), **Power monitoring:** (number of inputs, analog or digital, and which monitor is on by default); **Power outputs:** last, when the board has BECs or other regulated rails (each rail's voltage and current, and whether it's switchable: `4.6V BEC (2A), 9V BEC (2A, switchable)`). | `bug` if wrong, `style` if missing |
| T-S5 | `### Mechanical Data {#mechanical_data}`: **Dimensions:**, **Weight:**, and **Form factor:** when the board follows a standard (for example [Pixhawk Autopilot Bus](https://github.com/pixhawk/Pixhawk-Standards/blob/master/DS-010%20Pixhawk%20Autopilot%20Bus%20Standard.pdf)), linked. **Mounting hole spacing:** when the manufacturer gives it (FPV stack boards: `30.5 × 30.5mm`, `20 × 20mm`), with the screw size if given (`30.5 × 30.5mm, M4`); use this label, not "Mounting:", so the hole pattern isn't read as a second, conflicting board size. Operating temperature when the manufacturer gives it. | `style` if missing |
| T-S6 | **Form**: each item is one list entry, `- **Label:** value`, with the colon inside the bold and labels in sentence case as above. PX4 prefers no space between a value and its unit symbol (`3V`, not `3 V`; `480MHz`, `2MB`); a unit written as a word keeps its space (`115200 baud`). All the cases in a file are one finding (`SKILL.md`, "Report"). Dimensions give the unit once, at the end (`36 x 42 x 8.63mm`), not on every value. Voltage and current ranges are written `X to Y` with the unit on both figures (`6V to 27V`, `4.75V to 5.25V`), the most common form on board pages. Cell-count ranges are hyphenated (`2-6S`). Never use an en dash or tilde in either: convert a manufacturer's `6~27V` or `6–27V`. This applies throughout the page, not just Specifications. Battery cell counts use an upper-case `S` (`6S`, `2-6S`), never `6s` (`px4-doc-review` `grammar-style.md`, "Battery cell counts"). Sub-headings use First Letter Capitalisation, as the PX4 docs style guide requires for all headings (`Electrical Data`, not `Electrical data`). | `style` |
| T-S7 | Each hardware variant (a version sold separately with different parts, such as an extended-range IMU) whose parts need a later PX4 release than the badge says which release it needs ("The Extended Range needs PX4 v1.14 or later"). `board-sources.md`, "First PX4 release with a driver", says how to find it. | `bug` if missing: the badge reads as covering every variant |

A board page can add an item the list doesn't have (**OSD:**, **Airspeed:**); it goes in the sub-section it belongs to, in the same form.

**Links in Specifications.** Specifications stay terse.
Link the parts (processor, sensors, form factor) to their manufacturer pages. Put links to PX4 docs (ESC telemetry, MSP OSD, DroneCAN) in the body section that covers the feature, not in the spec list, even though the spec list mentions the feature first.
Don't report an unlinked first use in Specifications when a body section links it.
When no body section covers the feature, decide whether it needs one, because it needs setup or wiring, or has a limitation the reader must know about. If it does, add one (in Restructure mode) or report it as missing. If it doesn't, link the feature in the spec entry instead.
One link per spec list to a feature page the whole list depends on is fine (`8, all supporting [DShot](../peripherals/dshot.md)`).
An item the board doesn't have is left out, except **USB:** and **RC input:**, which say `No` when absent.

**A flat features list in place of Specifications.**
Pages copied from FPV-style boards often have `## Key Features` or `## Features`: one flat list mixing processor, sensors, connectors and power.
Report it as one finding on its heading line (T-P1, T-S1–T-S6), not as one finding per missing sub-section.
Its suggestion is the restructured section, written out in full below the tables in place of a placeholder stub:

- **Keep every fact.** Move each list item into the sub-section it belongs to (`Processor`, `Sensors`, `Interfaces`, `Electrical Data`, `Mechanical Data`), in the `- **Label:** value` form of T-S6.
  An item that fits no label (an optional flash chip, a connector type) goes in the closest sub-section as its own entry, not dropped.
- **Fill the gaps from the board source.** Add what T-S1–T-S4 require and the board files settle: the full part number and its core, flash and RAM (`board-sources.md`, "Processors"), each sensor's bus (`rc.board_sensors`, `spi.cpp`), internal and external I2C/SPI buses (`i2c.cpp`, `spi.cpp`), parameter storage (`CONFIG_BOARD_PARAM_FILE`, `FLASH_BASED_PARAMS`), and power monitoring (`board_config.h` ADC channels, `board_adc` in `rc.board_sensors`).
- **Cite each addition.** List, under the suggested block, every value that wasn't on the page with the file and line it came from, so the reviewer can check each one without redoing the work.
- **Ask for the rest.** Values only the manufacturer can supply (current draw, operating temperature) are left out of the block and named as questions for the author, never guessed.

Model, for a PAB module with an optional PX4IO:

```md
## Specifications {#specifications}

### Processor {#processor}

- **Main FMU processor:** [NXP i.MX RT1176](https://www.nxp.com/products/i.MX-RT1170) (Arm® Cortex®-M7 at 996MHz, 2MB RAM). The second Cortex®-M4 core is unused by PX4.
- **Code store:** no internal flash. Code executes in place from a 64MB external octal NOR on FlexSPI1, of which PX4 uses the first 4MB.
- **IO processor:** PX4IO v2, on carriers that fit one.

### Sensors {#sensors}

- **IMU:** [InvenSense ICM-45686](https://invensense.tdk.com/products/motion-tracking/6-axis/icm-45686/) (SPI1), [InvenSense IIM-20670](https://invensense.tdk.com/products/motion-tracking/6-axis/iim-20670/) (SPI2), [ST LSM6DSV80X](https://www.st.com/en/mems-and-sensors/lsm6dsv80x.html) (SPI3)
- **Barometer:** [Bosch BMP390](https://www.bosch-sensortec.com/en/products/environmental-sensors/pressure-sensors/bmp390/) (I2C2)
- **Magnetometer:** [ST IIS2MDC](https://www.st.com/en/mems-and-sensors/iis2mdc.html) (I2C3)
- **Heater:** closed loop on the ICM-45686 die temperature

### Interfaces {#interfaces}

- **PWM outputs:** 12 FMU outputs, plus 8 more from PX4IO on carriers that fit one
- **Serial ports:** 8 (`GPS1`, `GPS2`, `TELEM1`, `TELEM2`, `TELEM3`, `TELEM4`, PX4IO/`RC`, Debug Console)
- **I2C buses:** 4 (I2C3 internal, the rest external)
- **SPI buses:** 4, of which SPI6 is external with 2 chip selects and 2 data-ready lines
- **CAN buses:** 2 enabled by default. PAB pins out a third; no ARK carrier breaks it out.
- **Ethernet:** 100BASE-T (ENET2)
- **USB:** Yes
- **RC input:** Yes
- **Parameter storage:** FRAM (FM25V02A) on FlexSPI2
- **SD card:** MicroSD slot

### Electrical Data {#electrical_data}

- **Input voltage:** 5V
- **Current draw:** 500mA (300mA main system, 200mA heater)
- **Power monitoring:** 2 digital power bricks, INA226 by default

### Mechanical Data {#mechanical_data}

- **Dimensions:** 3.6 x 2.9 x 0.5cm
- **Weight:** 5.0g
- **Form factor:** [Pixhawk Autopilot Bus (PAB)](https://github.com/pixhawk/Pixhawk-Standards/blob/master/DS-010%20Pixhawk%20Autopilot%20Bus%20Standard.pdf)
```

### Where to Buy {#store}

| ID | Check | Severity |
| --- | --- | --- |
| T-B1 | A link to where the board can be bought (manufacturer store or listed resellers). | `style` |
| T-B2 | Each hardware variant sold separately has its own purchase link. | `minor` |
| T-B3 | **Wording**: one seller reads `Order from [<Store name>](<url>).`, with no "the" and an optional region in parentheses (`(US)`). This is the most common form on board pages. Several sellers are a bullet list of links, each with an optional region or note. | `style` |

### Pinouts {#pinouts}

| ID | Check | Severity |
| --- | --- | --- |
| T-N1 | Pinouts for every connector: pin, signal and voltage, as tables on the page or a linked public document from the manufacturer. A photo with connector names but no signals is not a pinout. | `bug` (board support guide, step 5) |
| T-N2 | A connector that follows a Pixhawk connector standard can say so and link [DS-009 Pixhawk Connector Standard](https://github.com/pixhawk/Pixhawk-Standards/blob/master/DS-009%20Pixhawk%20Connector%20Standard.pdf) instead of a table, but only if the whole connector complies. | `bug` if the claim is wrong |

### Power {#power}

| ID | Check | Severity |
| --- | --- | --- |
| T-W1 | Which ports take power (as labelled), their connector type, and whether two inputs give redundancy. | `style` if missing, `bug` if wrong |
| T-W2 | Battery monitoring: analog or digital, the monitor chip for digital, and which is enabled by default. | `bug` if wrong |
| T-W3 | The servo-rail warning when outputs aren't powered from the power input: "The PWM output ports are not powered by the POWER port. The output rail must be [separately powered](../peripherals/pwm_escs_and_servo.md) if it needs to power servos or other hardware." | `style` |
| T-W4 | A link to [Battery and Power Module Setup](../config/battery.md). | `minor` |
| T-W5 | Each power function is attributed to the board that has it. On a module, input selection, protection and the power connectors are the carrier's, so the carrier is the subject of the sentence ("The carrier selects between `POWER1`, `POWER2` and USB"). | `minor` |
| T-W6 | When the manufacturer's own power module for this board uses a different monitor chip from the one enabled by default, the page gives the parameters that switch it (for example [SENS_EN_INA226](../advanced_config/parameter_reference.md#SENS_EN_INA226) to 0 and [SENS_EN_INA238](../advanced_config/parameter_reference.md#SENS_EN_INA238) to 1), or links the power module page that does. | `minor` |
| T-W7 | When `rc.board_defaults` sets `CBRK_SUPPLY_CHK` to `894281` (`board-sources.md`, "Supply check circuit breaker"), the Power section has this warning: "::: warning<br>This board can't sense its 5V supply, so the [power supply check circuit breaker](../config/safety.md#power_supply_check_circuit_breaker) is set by default.<br>PX4 still measures the battery, but gives no battery warnings and triggers no battery failsafes.<br>:::". If the board does sense its 5V supply and still sets the breaker, ask the author why rather than use the stock text. | `bug` if missing: a reader can't tell the vehicle has no battery failsafe |

### Voltage Ratings {#voltage_ratings}

| ID | Check | Severity |
| --- | --- | --- |
| T-V1 | **Normal operation maximum ratings** for each power input and the USB input, in the order the board draws from them. | `style` if missing |
| T-V2 | **Absolute maximum ratings**: the range each input survives undamaged, including the servo rail. | `style` if missing |
| T-V3 | Figures match the Specifications section and any linked datasheet. | `bug` |
| T-V4 | Each limit is named as the source names it. A range whose upper figure is the absolute maximum says so ("5V nominal (4.8V minimum, 5.5V absolute maximum)"): "4.8V to 5.5V" reads as an operating range. This applies to **Input voltage:** under Electrical Data too. | `style` |
| T-V5 | When a protection threshold on the way in (an overvoltage cut-off on the board, its carrier or its power module) is above the absolute maximum of the board it feeds, the page warns that the supply must stay at or below that maximum. | `bug` if missing: a supply under the cut-off can still damage the board |

### PWM Outputs {#pwm_outputs}

| ID | Check | Severity |
| --- | --- | --- |
| T-PWM1 | Output count, split into IO (`MAIN`) and FMU (`AUX`) outputs when there's a PX4IO, saying "on carriers that fit one" when the IO is on the carrier. A capture channel (`board-sources.md`, "Capture channels") is named separately, as a capture channel with its timer, and isn't counted among the PWM outputs. The page says it can also be used as an extra PWM or OneShot output, and as DShot only if its timer has DMA. | `bug` if wrong, `style` if the extra-output use is missing |
| T-PWM2 | Which outputs support [DShot](../peripherals/dshot.md) and which support [bidirectional DShot](../peripherals/dshot.md#bidirectional-dshot-telemetry), as output ranges. IO outputs never support DShot. | `bug` if wrong, `style` if missing |
| T-PWM3 | The timer groups, as output ranges, and the rule that "All outputs within the same group must use the same output protocol and rate." | `bug` if wrong, `style` if missing |

### Telemetry Radios (Optional) {#telemetry}

Under Assembly, as `###`. Many existing pages have it as a `##` section before Serial Port Mapping; don't report that placement on an existing page.

| ID | Check | Severity |
| --- | --- | --- |
| T-T1 | Links [telemetry radios](../telemetry/index.md), names the `TELEM` ports as labelled, and says `TELEM1` needs no further configuration. | `style` |

### Ethernet {#ethernet} (if present)

| ID | Check | Severity |
| --- | --- | --- |
| T-E1 | Present when the board has Ethernet (`CONFIG_BOARD_ETHERNET=y`), absent otherwise. Gives the speed and links [PX4 Ethernet Setup](../advanced_config/ethernet_setup.md). For a 100BASE-T1 (2-wire automotive) port, says that a device with a standard Ethernet port needs a 100BASE-T1 media converter. | `style` if missing, `bug` if present on a board without it |

### SD Card (Optional) {#sd_card} (if present)

| ID | Check | Severity |
| --- | --- | --- |
| T-SD1 | Present when the board has an SD slot (`CONFIG_MMCSD=y`). Says where the slot is and links [SD Cards](../getting_started/px4_basic_concepts.md#sd-cards-removable-memory). | `style` |
| T-SD2 | When the board stores its parameters on the card (`CONFIG_BOARD_PARAM_FILE` under `/fs/microsd/`, and no FRAM or EEPROM), the heading drops "(Optional)" and becomes `## SD Card {#sd_card}`, keeping the anchor. The section then says that parameters can't be saved without a card. | `style` |

### Serial Port Mapping {#serial_port_mapping}

| ID | Check | Severity |
| --- | --- | --- |
| T-U1 | A table with columns `UART`, `Device`, `Port` (and `Flow Control` when any port has it), one row per configured UART, in `/dev/ttyS*` order. The Port column uses the short port names (`TELEM1`, `GPS1`, `RC`), the common form on board pages; a generic `URT<n>` port is written as printed, usually `UART<n>`. Text that tells the reader which value to choose in the UI uses the label the UI shows, from `Tools/serial/generate_config.py` (`Radio Controller`, `TELEM 1`, `UART 7`). Don't report the two as inconsistent. | `style` for form |
| T-U2 | Every row matches board source, including the debug console and the PX4IO link (`source-consistency.md`, "Serial port mapping"). | `bug` |
| T-U3 | An info note after the table names the UART the bootloader enables and its port label, as the only port `px4_uploader.py` can flash over (`board-sources.md`, "Bootloader UART"). Model: `ark_v6x.md#serial_port_mapping`. | `minor` |

### PX4 Bootloader Update {#bootloader} (if present)

Needed on a board that ships with a bootloader PX4 can't use, typically an FPV-style board sold with Betaflight, INAV or ArduPilot.
Every board has `extras/<vendor>_<board>_bootloader.bin`, so board source doesn't settle whether the section is needed: take it from the manufacturer, the PR or the page.
Existing pages have the heading with no anchor or with `{#bootloader}`; report a missing anchor (T-P9), but not the section's position on an existing page.

| ID | Check | Severity |
| --- | --- | --- |
| T-BL1 | Present when the board ships with a non-PX4 bootloader, absent otherwise. Says the board ships with other firmware (naming it when known) and that the PX4 bootloader must be flashed before PX4 can be installed. | `bug` if missing (a reader can't install PX4 on a new board) or if present on a board that ships with the PX4 bootloader |
| T-BL2 | Links the board's PX4 bootloader binary, preferably `https://github.com/PX4/PX4-Autopilot/raw/main/boards/<vendor>/<board>/extras/<vendor>_<board>_bootloader.bin` (older pages link a `.hex` under `docs/assets/`, which is fine while it exists), and the linked file exists in the PR or the repository. | `bug` if the file doesn't exist, `style` if not linked |
| T-BL3 | Links the flashing instructions, [PX4 Bootloader Flashing onto Betaflight Systems](../advanced_config/bootloader_update_from_betaflight.md) for a Betaflight or INAV board, with the page title as the link text ("this page" is `style`). | `style` |

### Building Firmware {#building_firmware}

| ID | Check | Severity |
| --- | --- | --- |
| T-F1 | The tip: "Most users will not need to build this firmware! It is pre-built and automatically installed by _QGroundControl_ when appropriate hardware is connected." When the badge is `main (PX4 vX.Y)` (a board not yet in a release), the plain tip is false until that release ships: the first line must be "Most users will not need to build this firmware (from PX4 vX.Y).", using the same version as the badge, so it stays true without an edit after the release (see `siyi-unifc-6-pico.md`, `cuav_x25-super.md`). Report the unversioned form on such a page as `style`, with a suggestion. Either form is fine once the board is in a release. | `style` |
| T-F2 | "To [build PX4](../dev_setup/building_px4.md) for this target:" followed by a ` ```sh ` block with `make <vendor>_<board>_default`, and the other targets for any variant `.px4board` files. | `bug` if the target doesn't exist, `style` if missing |

### Debug Port {#debug_port}

| ID | Check | Severity |
| --- | --- | --- |
| T-G1 | Names the port carrying the [PX4 System Console](../debug/system_console.md) and the [SWD interface](../debug/swd_debug.md), and links both. | `style` |
| T-G2 | Says whether it's the **FMU** or **IO** debug port (or both, when there are two). | `style` |
| T-G3 | Says whether the port follows [Pixhawk Debug Full](../debug/swd_debug.md#pixhawk-debug-full) or [Pixhawk Debug Mini](../debug/swd_debug.md#pixhawk-debug-mini), and links it. | `style` |
| T-G4 | A non-standard port gives the connector type, a pin/signal/voltage table, and whether a debug cable is supplied. | `bug` if missing (no one can connect a debugger) |
| T-G5 | The console UART matches `CONFIG_<UART>_SERIAL_CONSOLE` and the Serial Port Mapping table. | `bug` |

### Assembly {#assembly}

| ID | Check | Severity |
| --- | --- | --- |
| T-A1 | Opens with a link to the board's quick-start or wiring guide when one exists (`docs/en/assembly/quick_start_*.md`). The board's wiring diagram(s) go in the first sub-section, `### Wiring Diagram {#wiring_diagram}` (`Wiring Diagrams` for several), not in a separate `##` section. Existing pages use `## Assembly/Setup` after Where to Buy holding only this overview; that's the same section without sub-sections yet, so don't report its heading or position on an existing page. | `minor` |
| T-A2 | Contains `### Radio Control {#radio_control}` and `### GPS & Compass {#gps_compass}`, then `### Telemetry Radios (Optional) {#telemetry}`, `### CAN {#can}` when the board has a CAN bus (the pads or connector as printed, a link to [DroneCAN](../dronecan/index.md), and whether DroneCAN is enabled by default, linking [UAVCAN_ENABLE](../advanced_config/parameter_reference.md#UAVCAN_ENABLE)), and, when the board has an OSD (`CONFIG_DRIVERS_OSD*`), `### OSD {#osd}` saying how to connect the VTX or camera and which port and parameter it uses. Other connect-a-peripheral sections a board needs (RSSI, a camera or VTX power switch) also go here as `###`. GPS & Compass may defer to a quick-start guide; Radio Control may not. | per sub-section |

### Radio Control {#radio_control}

Every board page needs this section, because how RC reaches the firmware depends on the board's wiring and can't be worked out from the design name.
The heading is exactly `### Radio Control {#radio_control}`, under Assembly; `RC Input`, `RC`, `RC/SBUS` or `RC Setup` are `style` (T-P1). Existing pages have `## Radio Control` (and `## GPS & Compass`) at the top level, as ARK V6X-RT does; report the level or position only on a new page.
[ARK V6X-RT](https://docs.px4.io/main/en/flight_controller/ark_v6xrt.html#radio_control) is a good model for the content (not its `##` heading).

| ID | Check | Severity |
| --- | --- | --- |
| T-RC0 | The section exists. | `bug` |
| T-RC1 | Says RC is needed only for manual control, and links [selecting a transmitter/receiver](../getting_started/rc_transmitter_receiver.md). | `style` |
| T-RC2 | **Connection**: the RC port as labelled (in code style, as T-P7), its connector type, and whether it goes to the **FMU**, the **PX4IO**, or **both**. When it depends on the carrier or baseboard (a Pixhawk Autopilot Bus module, a board sold with several baseboards), each case separately. | `bug` if missing or wrong |
| T-RC3 | **Wiring limits**: any protocol the wiring rules out, and why. For example: the IO can't decode CRSF or GHST, so those receivers go on an FMU serial port; a single-wire or RX-only port can't carry CRSF/GHST telemetry; with no PPM capture pin there's no PPM on the FMU. | `bug` if a reader would wire a receiver that won't work, otherwise `style` |
| T-RC4 | **Built in**: the protocols built in on each path. For the IO, link the [`px4io` protocol list](../modules/modules_driver.md#px4io) rather than repeating it. | `bug` if wrong, `style` if missing |
| T-RC5 | **Enabled by default**: which protocols work with no configuration on each path, or that none does on the FMU. | `bug` if wrong or missing where the FMU needs configuration |
| T-RC6 | **Enabling others**: the parameters that map a protocol to a port (`RC_CRSF_PRT_CFG`, `RC_DSM_PRT_CFG`, `RC_GHST_PRT_CFG`, `RC_SBUS_PRT_CFG`, or `RC_PORT_CONFIG` for `rc_input`), linked to `../advanced_config/parameter_reference.md#<NAME>`, and that only one protocol can be active on a port. | `style` |
| T-RC7 | A PWM receiver (one wire per channel) needs a [PPM encoder](../getting_started/rc_transmitter_receiver.md#connecting-receivers); say so if the board has no PWM RC input. | `minor` |
| T-RC8 | **DSM binding and power**: when the page sends DSM (Spektrum) receivers to a port, binding from PX4 or _QGroundControl_ works there only if the bind pin reaches that port (`board-sources.md`, "DSM bind pin"); if it doesn't, the page says to bind another way. When the board switches the receiver supply (`SPEKTRUM_POWER`), the page says which pin gives the receiver its 3.3V. | `bug` if the port can't be bound from PX4 and the page doesn't say so, `style` for the power pin |

T-RC4 to T-RC6 can be one list per path, as the ARK V6X-RT page does.

### GPS & Compass {#gps_compass}

| ID | Check | Severity |
| --- | --- | --- |
| T-GP1 | Each GPS port in backticks, as labelled, with its connector type and what it carries (GPS, compass I2C, safety switch, buzzer, LED). | `bug` if wrong, `style` if missing |
| T-GP2 | Links [mounting the GPS/compass](../assembly/mount_gps_compass.md) (or `../gps_compass/index.md`). | `style` |
| T-GP3 | When the full GPS port carries a safety switch, says how it behaves by default. | `minor` |
| T-GP4 | The onboard magnetometer, if any, and whether an external compass is expected for yaw. | `style` |

### Further Information {#further_information}

| ID | Check | Severity |
| --- | --- | --- |
| T-I1 | Links the manufacturer's own documentation, and the schematic or block diagram if T-P8 is met by a link. | `style` |
| T-I2 | For a board on a reference design, links the design's standard and the [Pixhawk Series](../flight_controller/pixhawk_series.md) or reference-design page where siblings do. | `minor` |

### Discontinued boards

When a manufacturer discontinues a board that PX4 still builds, its page stays up for at least one more PX4 release, so users of the board can find it in that release's docs.
In a later release the page is replaced by a redirect to `autopilot_discontinued.md`, with the H1 kept in a comment and a `DOC REMOVED: <yyyymm>` note, and the board's entry on the category pages changes to an unlinked name with a "last published in [PX4 vX.Y](https://docs.px4.io/vX.Y/en/flight_controller/<page-stem>)" link.
These checks apply while the page is still up; the rest of the template applies too.

| ID | Check | Severity |
| --- | --- | --- |
| T-D1 | The H1 ends ` (Discontinued)`, and the `SUMMARY.md` entry ends ` - Discontinued`. | `style` |
| T-D2 | `<Badge type="info" text="Discontinued" px4_current="vX.Y" year="YYYY"/>` follows the T-O2 version badge on the same line. `px4_current` is the release being prepared on `main` when the board is marked (the one whose docs will still have the page), and `year` the year it's marked: both say when the page can become a redirect. | `style` |
| T-D3 | A warning box above the manufacturer warning (T-O3): "This flight controller has been [discontinued](../flight_controller/autopilot_discontinued.md) and is no longer commercially available.", followed by "It is still supported by PX4." The link goes to `autopilot_discontinued.md`; older pages link `autopilot_experimental.md`, which is `bug`. | `style` if missing, `bug` for the wrong link |
| T-D4 | Where to Buy keeps the store or product link (the product page usually still hosts the manufacturer's documents) and ends `(No longer available).` | `style` |
| T-D5 | The board is listed in `autopilot_discontinued.md`, and on its support-category page under that page's `## Discontinued` heading rather than in the main list. | `style` |
