# Existing power module page issues

A work list of problems on power module pages that were already in `docs/en/` when this skill was written, for fixing in separate docs PRs.
It is **not** a source of truth: no lens reads it, and nothing here is cited as evidence in a review.

Snapshot from a survey of the pages on 10 December 2026, against PX4 upstream `main` at `506625d` (9 December 2026).
The five Agam pages were in an open PR (30261) at the time and are not listed.
Line numbers are left out: they drift.
Most items have not been verified individually (those citing `src/` or `boards/` were checked against the source at that commit): check each before fixing it, and delete an item once it's fixed upstream.

## Configuration that may not work as written

- **No configuration at all on digital modules.** `holybro_pm03d.md` is a digital module with no chip named and no PX4 configuration section.
- **Current range that may be the wrong chip's default.** `holybro_pm02d.md` gives "Max current sensing 164A", which is the `INA226_CURRENT` default (`src/drivers/power_monitor/ina226/ina226_params.yaml`), but the current PM02D uses an INA228 (default 327.68A). Possibly carried over from the INA226 version; check with Holybro.
- **Analog values without parameter names.** `cuav_hv_pm.md` ("Voltage divider: 18", "Amps per volt: 24"), `sky-drones_smartap-pdb.md` and `holybro_pm06_pixhawk4mini_power_module.md` give values as plain labels; none names or links `BAT1_V_DIV`/`BAT1_A_PER_V`. `holybro_pm02.md` and `holybro_pm07_pixhawk4_power_module.md` give no values at all.
- **PM06 divider** `18.182` doesn't match the Pixhawk FMUv5/v6C default `18.1` (`boards/px4/fmu-v5/init/rc.board_defaults`); the page should say which to use.
- **SmartAP PDB** values match `boards/sky-drones/smartap-airlink/init/rc.board_defaults`, but that file also sets `BAT_V_OFFS_CURR 0.413`, which the page doesn't mention.
- **ARK PAB** "Enable the SENS_EN_INA226 parameter if it not enabled." is unformatted and unlinked (ARK controllers enable it by default, so the step is a no-op there).
- **DroneCAN modules** don't say `UAVCAN_SUB_BAT` is off by default; `dronecan/raccoonlab_power.md` has no configuration.

## Missing on every page

- **Firmware Support.** No digital page says the INA driver isn't in every build (INA226 in 63, INA228 and INA238 in 29 of 136 board configurations at `506625d`).
- **Pinouts as tables.** No page has a pinout table; `holybro_pm02d.md` and `holybro_pm03d.md` share `pm02d_pinout.png`, `cuav_hv_pm.md` has only an image, the ARK pages link only to the PAB carrier pinout.
- **Compatibility note.** The ARK pages and `cuav_hv_pm.md` don't say which kind of power port the module needs.
- **Explicit anchors** on skeleton headings.

## Naming, headings and form

- **H1 typo.** `dronecan/cuav_can_pmu.md`: "CAUV CAN PMU".
- **SUMMARY labels.** Most entries predate PM-L1's `<Manufacturer> <Model> PM (digital)` / `PDB` form and are updated as each page is reviewed: "ARK PAB Power Module", "ARK 12S PAB Power Module", "ARK 12S Payload Power Module", "CUAV HV pm", "Holybro PM02", "Holybro PM07", "Holybro PM06 V2", "Holybro PM02D (digital)", "Holybro PM03D (digital)", "Sky-Drones SmartAP PDB" (and the DroneCAN entries, which keep their names). Holybro entries also aren't in model order.
- **Headings** on the old pages: `## Hardware Specifications` (ARK, CUAV CAN, Pomegranate), `## Wiring/Connections` (Holybro), `## PX4 Setup` (ARK), `## Flight Controller Setup` (CUAV CAN, Pomegranate), `## Enable HV PM` (CUAV HV), `## Features` (PM03D), `## Mechanical Specifications` (PM06), `## Size and Weight` (SmartAP), `## Where to buy` (SmartAP, lower-case b), `:::tip` without a space (CUAV HV).
- **See Also with only a home-page link** on the ARK pages.

## Copy errors and typos

- `holybro_pm03d.md`: hero image alt text "Pixhawk5x Upright Image"; Package Contents lists "1x PM06 board"; the Connections sub-list under Specifications isn't indented.
- `holybro_pm02.md`: "capacito".
- `sky-drones_smartap-pdb.md`: "extremenly".

## Images

- ARK pages reference `../../assets/hardware/power_module/ark_power_modules//<file>` (doubled slash).
- `holybro_pm06_pixhawk4mini_power_module.md` uses two folders (`holybro_pm06/`, `holybro_pm06_14s/`).
- `cuav_hv_pm.md` has no hero image.
