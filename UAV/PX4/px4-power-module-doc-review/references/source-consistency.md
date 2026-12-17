# Lens: source consistency

Does the page say what PX4 does with the module?

Most of a power module page restates settings that already exist in the source: which `SENS_EN_*` parameter to set, whether the flight controller finds the module by itself, what shunt and current range the driver assumes, the analog scaling, what a DroneCAN node needs.
When the page and the source disagree, the reader enables the wrong chip, leaves a shunt at the default so every current reading is off by a factor, or waits for a module PX4 never starts.
Work every checkable claim, not a sample.

Read `references/power-sources.md` in full before starting: it says which file answers which question.

This lens owns the *correctness* half of every `page-template.md` check: where a check's severity says "`bug` if wrong", you decide whether it's wrong.
Whether the content is *present* and in the right form is `completeness.md`'s job.
Cite the check ID alongside the source evidence (`PM-A3; ina228_params.yaml:28 default: 0.0005`).

## Method

1. **Start from the power module facts worksheet** (`power-sources.md`) the main agent filled in, and re-open a source file only to confirm a value you're about to cite or one the worksheet marks `unknown`.
   If you find a worksheet value wrong, report that and use the corrected value.
2. **List every checkable claim on the page** that falls in the lookup table: parameter names, values and defaults; the chip; the shunt; "detected automatically"; Kconfig keys and firmware availability; analog scaling values; DroneCAN parameters; commands and topics; ports and connectors claimed to follow a standard.
   Include the page's index entry and any flight-controller page in scope that describes the module.
3. **Check each claim** against the file the lookup table names, and record the file and line whatever the outcome.
4. **Check the other direction**: what the source requires that the page doesn't say (a non-default shunt, an enable parameter on controllers that don't auto-detect, `UAVCAN_SUB_BAT`, which is off by default).
5. **For a family page or a page with variants, do steps 2 to 4 once per product or variant**, against the chip and shunt the page gives it.

## Rules

### Chip and enable parameter

This is where digital module pages most often go wrong, so work it first.

- The chip the page names matches the manufacturer facts. A page that names none, for a digital module, is `style` (PM-S3) and a question for the manufacturer, since the enable parameter depends on it.
- The `SENS_EN_<CHIP>` the page sets is for that chip. Enabling `SENS_EN_INA226` for an INA228 module, or the reverse, is `bug` (PM-A1).
- For variants on different chips (a 6S version on INA226 and a 12S version on INA228), each variant gets its own parameter, and the page says which is which (PM-O10, PM-M4).
- The INA228 and INA238 share address 0x45, so `i2c_launcher` can start either; a page that relies on auto-detection for one of them is right only if the driver it starts is the one the chip needs. Raise a question when the manufacturer facts don't settle the chip.

### Detection

- **"Detected automatically", "plug and play", "no configuration needed"**: true only on a flight controller whose `rc.board_sensors` runs `i2c_launcher` when no `SENS_EN_*` is set, for a chip and address `i2c_launcher` probes (`power-sources.md`, "Detection and start-up").
  The claim with no controller named, or naming a controller that doesn't run `i2c_launcher`, is `bug` (PM-A1).
  A version qualifier ("PX4 v1.15 or later") is checked against the first release containing the `i2c_launcher` start lines on that board, not just the `i2c_launcher` commit: a board added later had it from its first release.
- **"Disable `SENS_EN_INA226` first"**: necessary on controllers whose `rc.board_defaults` sets it to `1` (ARK), harmless elsewhere. It isn't a finding unless the page says it's needed on a controller that doesn't set it; then it's `minor`.
- A page that tells the reader to set `SENS_EN_*` where the named controller auto-detects isn't wrong (an explicit enable overrides detection); don't report it.

### Shunt and current range

- **Shunt.** The page's `<CHIP>_SHUNT` value equals the manufacturer's shunt in ohms (`0.1mΩ` is `0.0001`; two `0.2mΩ` in parallel is `0.0001`).
  A non-default shunt with no instruction is `bug` (PM-A3): current reads high by the ratio.
  A page that sets the shunt but doesn't give the shunt in Specifications is `style` (PM-S3), and the value is an inference about the hardware until the manufacturer confirms it (`shared.md`).
- **Current range.** A `<CHIP>_CURRENT` value is within the parameter's `max:`, and at least the module's burst rating if the page says to set it to that.
  When the module's burst or rated current exceeds the default and the page says nothing, that's `style` (PM-A4): readings saturate.
- **Resolution claims** are checked against the driver's arithmetic (`power-sources.md`, "Driver parameters"); a resolution the driver can't deliver is `bug`.
- **"Max current sensing"** in Specifications that equals a driver default rather than a manufacturer figure (164A on an INA228 page) is suspect: check it against the manufacturer facts and report a mismatch as `bug` (PM-S2).

### Analog scaling

- The `BAT1_V_DIV` and `BAT1_A_PER_V` values the page gives match the manufacturer facts.
  A value that differs is `bug` (PM-A5).
- "No configuration needed" or "uses the default values" is checked against the named controllers' `rc.board_defaults`; a controller with different defaults, or none (`-1`), makes the claim `bug` there.
- Analog values given as plain labels ("Voltage divider: 18") without the parameter names are `style` (PM-P11, PM-A5).
- A digital or DroneCAN page that tells the reader to set or calibrate `BAT1_V_DIV`/`BAT1_A_PER_V` is `bug` (PM-A5).
- A divider for a 6.6V ADC input (rather than DS-009's 3.3V) is called out on the page when the manufacturer facts show it.

### DroneCAN

- `UAVCAN_ENABLE` is `2` or `3`; a page giving `1` must also say to configure node IDs manually.
- `UAVCAN_SUB_BAT` is set (default `0`), to a value that exists (`1` Raw data, `2` Filter data), and not `2` for a node that sends only CUAV `CBAT`.
  Missing is `bug` (PM-A6).
- Node parameters are attributed to the node's firmware (PM-C1); a flight-controller parameter name used for a node setting, or the reverse, is `bug`.
- `BAT1_SOURCE` set to `1` (External) when the page tells the reader to use the CAN module as battery 1 is checked against `src/lib/battery/module.yaml`.

### Firmware support

Check the Firmware Support section, and anything the opening says about availability, against the worksheet's "In firmware" rows:

- The Kconfig key exists, with `CONFIG_` and `=y`, and is the one for the module's chip.
- A page saying the driver is in every build is `bug` (PM-F1); none is.
- A claim that a named flight controller includes the driver is checked against that board's `default.px4board`.

### Battery parameters

- Every `BATn_*` parameter the page names exists, and a second module is configured with the `BATn_*` set its port maps to (`-t` index in `rc.board_sensors`).
- Battery setup copied onto the page (cell count, full and empty voltage) agrees with `config/battery.md`; a page that contradicts it is `bug`.

### Features PX4 doesn't use

A vendor feature list on the page (`shared.md`, "Manufacturer facts") that names something PX4 doesn't use or support, with nothing saying so, is `style` (PM-S5).
Check each feature that implies PX4 behaviour (SMBus smart-battery data, a temperature reading, redundant monitors, a configuration app) against the source.

### Commands, topics and messages

- Every command and option the page shows is in the driver's usage block (`ina228 status`, `ina228 start -X -b 1`); an option the parser doesn't accept is `bug`.
- The topic the page names is the one published: `battery_status` (PM-T2).
- The module reference link uses the right anchor (`../modules/modules_driver.md#ina228`).

### Physical specifications and wiring

Ratings, regulator outputs, connectors, dimensions and weight aren't in the source.
Check them against the manufacturer facts, against the same figures elsewhere on the page, and a claimed Pixhawk-standard analog connector against DS-009 pin by pin (PM-N2).
A figure the manufacturer facts contradict is `bug`.
A figure they don't cover is not a finding; return it as an unproven claim for the notes below the tables.
Where the facts are marked `not read`, every wiring claim on the page is unverified: say that once below the tables rather than once per claim.

- The flight-controller supply voltage on the page is within what the named controllers' pages give as their power-input range; a supply outside it is `bug` (PM-W2).
- **Compatibility** (PM-O8): the kind of port the page says the module needs matches the kind; a digital module said to work on an analog port, or the reverse, is `bug`.

### Wiring images

Check what each pinout, wiring or connector image shows (`shared.md`, "Wiring images") against the page's tables and text, against the other images on the page, and against the manufacturer facts, pin by pin.
Report a disagreement on the line the image is referenced from.
A wiring image showing a flight controller with the other kind of power port (an analog module wired to a Pixhawk 6X `POWER1`) is `bug`.

### Links to manufacturer material

- A link labelled as setup or wiring instructions has to lead to that content (PM-I3).
- A setup page written for another autopilot (ArduPilot `BATT_MONITOR`) is never the page's PX4 configuration (PM-A8).
- The document the page links is the current one in the manufacturer facts (PM-I1).

## Severity

A claim the source contradicts is `bug`.
Something the source requires that the page doesn't say is `bug` when the module won't work or will read wrongly without it (an enable parameter on a controller that doesn't detect it, a non-default shunt, `UAVCAN_SUB_BAT`), and `style` otherwise.
A claim you can't check against any source is not a finding.

## What this lens doesn't cover

Page form and shared wording (`sibling-comparison.md`), required content and listings (`completeness.md`), and prose (`px4-doc-review`).
