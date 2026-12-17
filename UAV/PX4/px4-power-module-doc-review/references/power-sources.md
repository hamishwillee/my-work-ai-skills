# Power module sources

Where each claim on a power module page can be checked in the PX4 source, and how to read it.
Read the files at the PR's head SHA.

Source says what PX4 *does* with the module, not everything the module *can do*.
A page claim with no source counterpart (a current rating, a BEC output, a connector, a weight) is checked against manufacturer material or left as a question; a page claim the source *contradicts* is a `bug`.

The values quoted below were read at PX4-Autopilot upstream `main` `506625d` (9 December 2026).
They are a map, not evidence: re-read every value you cite at the head SHA, since parameters, defaults and counts change.

**Read the PX4 upstream, not a fork.**
A reviewer's clone often has `origin` pointing at their own fork, whose `main` can be weeks old.
Use the remote whose URL is `github.com/PX4/PX4-Autopilot` (`git -C <clone> remote -v`; often named `upstream`), and fetch it before reading.

## Where the source is

| Kind | Source |
| --- | --- |
| Digital (I2C) | The driver in `src/drivers/power_monitor/<chip>/`: `<chip>.cpp`/`.h` (registers, ADC range, address), `<chip>_params.yaml` (`SENS_EN_<CHIP>`, `<CHIP>_SHUNT`, `<CHIP>_CURRENT`), `Kconfig` (`DRIVERS_POWER_MONITOR_<CHIP>`). Detection: `src/systemcmds/i2c_launcher/i2c_launcher.hpp` (the chips and addresses it probes) and the flight controller's `boards/<vendor>/<board>/init/rc.board_sensors` (what starts, and when). Board overrides: `init/rc.board_defaults`. |
| Analog | `src/modules/battery_status/module.yaml` (`BAT${i}_V_DIV`, `BAT${i}_A_PER_V`, `BAT${i}_V_CHANNEL`, `BAT${i}_I_CHANNEL`, `BAT_V_OFFS_CURR`), `analog_battery.cpp`; board defaults in `boards/<vendor>/<board>/init/rc.board_defaults` (`param set-default BAT1_V_DIV ...`). The `BOARD_BATTERY1_V_DIV`/`_A_PER_V` macros in `board_config.h` are no longer read (commit `daa925137c`, January 2022), so a board's real default is its `rc.board_defaults` line, or `-1` (unset) when there is none. |
| DroneCAN | `src/drivers/uavcan/sensors/battery.cpp` (handles `uavcan.equipment.power.BatteryInfo`, `ardupilot.equipment.power.BatteryInfoAux` and `cuav.equipment.power.CBAT`), `UAVCAN_SUB_BAT` and `UAVCAN_ENABLE` in `src/drivers/uavcan/uavcan_params.yaml`. The node's own firmware is a PX4 cannode board under `boards/` only for a PX4 node; otherwise its parameters come from its vendor. |
| Battery estimation, shared by all | `src/lib/battery/module.yaml` (`BAT${i}_SOURCE`, `BAT${i}_N_CELLS`, `BAT${i}_V_CHARGED`, `BAT${i}_V_EMPTY`, `BAT${i}_CAPACITY`, `BAT${i}_R_INTERNAL`), documented for readers in `docs/en/config/battery.md`. |
| ModalAI VOXL | `src/drivers/power_monitor/voxlpm/` (INA231 or LTC2946), started by `modalai` board scripts only; no `SENS_EN_*`. |

## Power module facts worksheet

The main agent fills this in once, in Scope, and passes it to every lens.
Each value carries the file and line it came from, so a lens can cite it as evidence without re-reading.
Take line numbers from each file on its own (`grep -n` on that file), never from several files printed together.
A value the files don't settle is written `unknown` with what was searched, never guessed.

**A comment is not proof.**
Record what the code does, not what a comment, usage text or parameter description says it does.
For example, the `BAT${i}_V_DIV` description says `-1` means "use the board default", but nothing reads the board macro any more: the default comes from `rc.board_defaults` or doesn't exist.

| Fact | Value | Source (file:line) |
| --- | --- | --- |
| Kind, and the driver that reads the module | | |
| `SENS_EN_<CHIP>`: default, reboot required | | |
| `<CHIP>_SHUNT`: default; the module's shunt; whether the page must set it | | |
| `<CHIP>_CURRENT`: default, maximum; the module's maximum current; whether the page must raise it | | |
| I2C address the driver uses by default (`-a`), and the module's address | | |
| Auto-detection: is the chip at that address in `i2c_launcher`'s list | | |
| For each flight controller the page names: does its `rc.board_sensors` run `i2c_launcher` when no `SENS_EN_*` is set; does its `rc.board_defaults` set another chip's `SENS_EN_*` to `1` that must be cleared; which bus and battery index each `POWER` port maps to | | |
| Kconfig key; boards setting it, of all `default.px4board`; whether the named flight controllers set it | | |
| Analog: `BAT1_V_DIV` and `BAT1_A_PER_V` defaults on the flight controllers the page names; the module's values | | |
| DroneCAN: `UAVCAN_ENABLE` values that start sensors; `UAVCAN_SUB_BAT` values and default; the messages the node publishes and whether the bridge handles them | | |
| Commands and options (`<chip> status`, `-t`, `-a`); topics | | |
| Module reference anchor | | |
| First release with what the page needs (for the badge) | | |

## Digital modules

### Driver parameters

As read at `506625d` (`src/drivers/power_monitor/<chip>/<chip>_params.yaml`; every one is `reboot_required: true`):

| Chip | Enable | Shunt default | Current default (max) | Default address | Kconfig key; boards (of 136) |
| --- | --- | --- | --- | --- | --- |
| INA226 | `SENS_EN_INA226` (0) | `INA226_SHUNT` 0.0005Ω | `INA226_CURRENT` 164A (200A) | 0x41 | `CONFIG_DRIVERS_POWER_MONITOR_INA226`; 63 |
| INA228 | `SENS_EN_INA228` (0) | `INA228_SHUNT` 0.0005Ω | `INA228_CURRENT` 327.68A (1638.4A) | 0x45 | `CONFIG_DRIVERS_POWER_MONITOR_INA228`; 29 |
| INA238 | `SENS_EN_INA238` (0) | `INA238_SHUNT` 0.0005Ω | `INA238_CURRENT` 327.68A (1638.4A) | 0x45 | `CONFIG_DRIVERS_POWER_MONITOR_INA238`; 29 |
| INA220 | `SENS_EN_INA220` (0) | `INA220_SHUNT_BAT` 0.0005Ω | `INA220_CUR_BAT` 164A (500A) | 0x41 | `CONFIG_DRIVERS_POWER_MONITOR_INA220`; 6 |

What follows from them:

- **Shunt.** A module whose shunt isn't 0.5mΩ needs `<CHIP>_SHUNT` set, or every current reading is wrong by the ratio.
  0.1mΩ (ARK 12S, Agam DPM04) means `0.0001`.
  The page must give the value whenever it differs from the default (PM-A3); when it equals the default, saying nothing is right and saying to set it is harmless.
- **Current range.** `<CHIP>_CURRENT` is the full-scale current: readings above it saturate.
  A module rated above the default (the INA226 default of 164A is below many 12S modules' burst rating) needs the page to say to raise it.
  On the INA228 the driver also picks the ADC range from it: when shunt × current is at most 40.96mV it uses the fine range (`ina228.cpp`, the constructor: "Pick the ADC range so the device doesn't clip at the configured max current"); the current LSB is also `<CHIP>_CURRENT` divided by a fixed count, so a value set far higher than needed costs resolution. A page note about that is right; check its numbers against the driver.
- **Address.** The driver's default address is in its usage block (`-a`; `docs/en/modules/modules_driver.md#<chip>`) and in the driver header.
  A module strapped to another address needs the driver started with `-a`, which no parameter does: that's a firmware question, not a page fix.

### Detection and start-up

What starts a digital driver is the flight controller's `init/rc.board_sensors`, so the right instruction depends on the controller:

- **Explicit enable.** Boards with digital power ports start `<chip> -X -b <bus> -t <index> -k start` when `param compare SENS_EN_<CHIP> 1` is true (21 boards' `rc.board_sensors` start an INA driver at `506625d`).
  So by default, nothing starts unless the parameter is set, or the board does the next thing.
- **Auto-detection.** On 9 boards at `506625d` (`grep -rl i2c_launcher boards --include=rc.board_sensors`: `px4/fmu-v6x`, `px4/fmu-v6xrt`, `agam/fmu-v6xrt`, `cuav/fmu-v6x`, `syro/fmu-v6x`, `accton-godwit/ga1`, `nxp/mr-navq95`, `nxp/mr-tropic`, `nxp/tropic-community`), when no `SENS_EN_*` is set the script runs `i2c_launcher start -b <bus>`, which probes `ina226` at 0x41 and `ina228` and `ina238` at 0x45 (`src/systemcmds/i2c_launcher/i2c_launcher.hpp`, `_devices[]`) and starts the driver it finds.
  `i2c_launcher` was added in commit `fbc95ff4bd` (September 2023); the first release containing it is PX4 v1.15.
  "Detected automatically on <board>" is true only for a board on this list, a chip in `_devices[]`, and a module at that chip's address; "detected automatically" with no board named is `bug` (most boards don't).
- **Board defaults that block it.** A board whose `rc.board_defaults` sets `SENS_EN_INA226 1` (ARK `fmu-v6x`, `fmu-v6xrt`, `fmu-v6s`, `pi6x`) starts the INA226 driver for every module, so a module with another chip needs `SENS_EN_INA226` set to `0` there as well as its own enabled.
  That's why the ARK and Agam pages say "disable `SENS_EN_INA226`": right on those boards, unnecessary elsewhere.
  CUAV X25 boards set all three to `0` and start their own.
- **The battery index.** `-t` selects which `BATn_*` parameters the instance uses; the board maps `POWER1` to `-t 1` and `POWER2` to `-t 2`. A page that tells the reader to configure `BAT2_*` for a second module is checked against the board's mapping.

The instruction a page gives is right when it works on the flight controllers it names and doesn't claim more.
The usual safe form is: enable the module's `SENS_EN_<CHIP>` (disabling any other `SENS_EN_*` the controller enables), reboot, set the shunt if it isn't the default, reboot (PM-A2).
A page may say a named controller detects the module automatically, when the source shows it.

### Analog scaling on a digital module

`BAT1_V_DIV` and `BAT1_A_PER_V` apply only to the analog path.
A digital module page saying not to set them (or that QGroundControl's voltage divider and amps-per-volt fields don't apply) is right and useful; a page telling the reader to calibrate them for a digital module is `bug`.

## Analog modules

- The module's scaling is given as a voltage divider (`BAT1_V_DIV`, volts at the battery per volt at the ADC pin) and amps per volt (`BAT1_A_PER_V`).
  Both default to `-1` in `src/modules/battery_status/module.yaml`; a board that ships values sets them in its `rc.board_defaults`.
  Pixhawk FMUv5 and FMUv6C, for example, set `18.1` and `36.367515152` (`boards/px4/fmu-v5/init/rc.board_defaults`).
- A page should give the module's values, linked, and say they're set in QGroundControl's Power setup or directly (PM-A5).
  "No configuration needed" is right only for the flight controllers whose defaults match, and only when the page names them.
- DS-009 sets the analog signal range: CURRENT 0–3.3V for 0–60A by default (0–120A for high-power units), VOLTAGE 0–3.3V.
  A module meant for a 6.6V ADC input (some flight controllers have one) has to say so; its divider value then differs.
- `BAT_V_OFFS_CURR` is the current-sense offset; a module or board needing it says so (`sky-drones/smartap-airlink` sets `0.413`).

## DroneCAN modules

- `UAVCAN_ENABLE` must be `2` (Sensors Automatic Config) or `3` for any DroneCAN sensor; reboot.
- `UAVCAN_SUB_BAT` defaults to `0` (Disable): the page must say to set it.
  `1` (Raw data) publishes the node's values as they arrive, `2` (Filter data) runs them through PX4's battery library; Filter isn't supported for CUAV `CBAT` messages (`uavcan_params.yaml`, `UAVCAN_SUB_BAT` description).
  Check the value the page gives against the messages the manufacturer says the node publishes.
- Node parameters (cell count, capacity, calibration on the node) are named as the node's firmware names them and set through [QGC Cannode Parameter Configuration](../dronecan/index.md#qgc-cannode-parameter-configuration), never as flight-controller parameters.

## Pixhawk power connector

**Analog.** [DS-009 Pixhawk Connector Standard](https://github.com/pixhawk/Pixhawk-Standards/blob/master/DS-009%20Pixhawk%20Connector%20Standard.pdf), section "Analog Power" (page 8–10 of the PDF), on the JST-GH series the whole standard uses:

| Pin | Signal | Volt |
| --- | --- | --- |
| 1 (red) | VCC | +5.3V |
| 2 (blk) | VCC | +5.3V |
| 3 (blk) | CURRENT | +3.3V |
| 4 (blk) | VOLTAGE | +3.3V |
| 5 (blk) | GND | GND |
| 6 (blk) | GND | GND |

"The VCC lines have to offer at least 2.5A continuous and should default to 5.3V. A lower voltage of 5V is still acceptable, but discouraged."
An analog module whose FC-side connector is a 6-pin JST-GH in this order can say it follows the Pixhawk analog power connector standard, linked, instead of giving a table (PM-N1).

**Digital.** No Pixhawk standard publishes a pin table for the digital (I2C) power input.
DS-010 (Pixhawk Autopilot Bus) lists the FMUv5X and FMUv6X power inputs as "digital" and DS-012 (FMUv6X) describes the redundant power inputs, but neither gives a connector or pin order (checked December 2026).
In practice FMUv5X/v6X-style controllers use a 6-pin 2.00mm Molex CLIK-Mate `POWER1`/`POWER2` port (`docs/en/flight_controller/pixhawk6x.md`, "Voltage Ratings") wired `VCC VCC SCL SDA GND GND` (`docs/en/flight_controller/radiolink_pix6.md`, `syro_v6x.md` pinout tables).
So a digital module page names the FC-side connector (series and pin count) and gives a pin table (PM-N1), or names the flight-controller port it matches pin for pin and links that port's pinout.
A cable with a custom wiring order (Agam DPM04: "Do not use an off-the-shelf CLIK-Mate cable") always needs its table.

Signal names in a module's table can be from the module's side; check VCC, GND and the two I2C lines are on the same pins as the flight controller's port, not that the labels match.

## Lookup table

| Page claim | Source | What to look for |
| --- | --- | --- |
| **Chip, enable parameter** | `<chip>_params.yaml` | `SENS_EN_<CHIP>`, default `0`, `reboot_required`. |
| **Shunt value** | `<chip>_params.yaml`, manufacturer facts | `<CHIP>_SHUNT` default `0.0005`; the module's shunt from the manufacturer. |
| **Current range, resolution** | `<chip>_params.yaml`, `<chip>.cpp` | `<CHIP>_CURRENT` default and `max:`; how the driver derives the LSB and ADC range. |
| **Detected automatically** | `i2c_launcher.hpp`, `rc.board_sensors` | "Detection and start-up" above. |
| **Disable another chip first** | `rc.board_defaults` | `param set-default SENS_EN_INA226 1` on the named controller. |
| **In firmware** | `<chip>/Kconfig`, `boards/**/default.px4board` | "In firmware" below. |
| **Analog scaling** | `battery_status/module.yaml`, `rc.board_defaults` | `BAT${i}_V_DIV`, `BAT${i}_A_PER_V`, and each named controller's defaults. |
| **Battery setup** | `src/lib/battery/module.yaml`, `config/battery.md` | `BAT${i}_SOURCE` (`0` "Power Module / Analog" covers analog and I2C monitors; `1` External for MAVLink or CAN), `BAT${i}_N_CELLS`, `BAT${i}_V_CHARGED`, `BAT${i}_V_EMPTY`, `BAT${i}_CAPACITY`. |
| **DroneCAN** | `uavcan_params.yaml`, `uavcan/sensors/battery.cpp` | "DroneCAN modules" above. |
| **Commands** | the driver's usage block, `docs/en/modules/modules_driver.md` | `<chip> start`, `stop`, `status`; `-X`, `-b`, `-a`, `-t`, `-k`. `i2c_launcher start -b <bus>`. |
| **Topics** | `msg/versioned/BatteryStatus.msg` | `battery_status` (`listener battery_status` shows voltage, current, remaining). `power_monitor` is a different topic, published by `voxlpm` for its regulator rail. |
| **Module reference anchor** | `docs/en/modules/modules_driver.md` | `#ina220`, `#ina226`, `#ina228`, `#ina238`. |
| **First release** (for the badge, PM-O2) | git history, `docs/en/releases/main.md` | The first release tag containing the commit that added what the page needs: `git tag --contains <sha> \| grep -E '^v1\.[0-9]+\.0$' \| sort -V \| head -1`. A feature only on `main` takes the version `releases/main.md` says `main` is heading for (PX4 v2.0 in December 2026). A module supported by existing drivers gets no badge. |

## In firmware

| Key | What it builds | How to read it |
| --- | --- | --- |
| `CONFIG_DRIVERS_POWER_MONITOR_INA226=y` | `ina226` | `default n`; 63 of 136 `default.px4board` files at `506625d`. |
| `CONFIG_DRIVERS_POWER_MONITOR_INA228=y` | `ina228` | `default n`; 29 of 136. |
| `CONFIG_DRIVERS_POWER_MONITOR_INA238=y` | `ina238` | `default n`; 29 of 136. |
| `CONFIG_DRIVERS_POWER_MONITOR_INA220=y` | `ina220` | `default n`; 6 of 136. |
| `CONFIG_DRIVERS_UAVCAN=y` | DroneCAN on the flight controller, including the battery bridge | Count it the same way. |

Count with `grep -l "<key>=y" boards/*/*/default.px4board | wc -l` and `ls boards/*/*/default.px4board | wc -l`, at the head SHA.
Many of the 136 are boards with no digital power port (analog-only controllers, CAN nodes, IO boards), so "in 29 of 136 board configurations" understates its reach among FMUv6X-class controllers: name whether the flight controllers the page names set the key, and say in Firmware Support how to check any other board.
No INA driver is in every build, so every digital module page needs Firmware Support (PM-F1); an analog module needs none (the analog path is in `battery_status`, which every flight controller builds).

## Modules and their pages

A starting map for choosing comparators; confirm each row at the base SHA before relying on it.
`existing-page-issues.md` lists known problems on many of these pages: don't use a page as a comparator for a section it gets wrong.

| Page | Kind | Monitor | Exemplar for |
| --- | --- | --- | --- |
| `power_module/ark_12s_pab_power_module.md`, `ark_12s_payload_power_module.md` | digital | INA238, 0.1mΩ | the shunt step, the `SENS_EN_INA226` disable step, grouped specifications |
| `power_module/ark_pab_power_module.md` | digital | INA226, 0.5mΩ | a module whose shunt is the default |
| `power_module/holybro_pm02d.md` | digital | INA228 (older INA226) | variant note, compatibility `::: info`, parameter links |
| `power_module/holybro_pm03d.md` | digital, with power distribution | not stated | (no chip, no configuration) |
| `power_module/agam_dpm01_powermodule.md` … `agam_pdb01_powermodule.md` (PR 30261) | digital, PDB | INA226/INA228 | INA228 current-range note (DPM04) |
| `power_module/holybro_pm02.md` | analog | | compatibility `::: info` |
| `power_module/holybro_pm06_pixhawk4mini_power_module.md`, `holybro_pm07_pixhawk4_power_module.md` | analog, with power distribution | | divider and amps-per-volt values (PM06), mechanical specifications |
| `power_module/cuav_hv_pm.md` | analog | | analog configuration values |
| `power_module/sky-drones_smartap-pdb.md` | analog, with power distribution | Hall sensor | analog values that match a board's defaults |
| `dronecan/cuav_can_pmu.md` | DroneCAN | node | DroneCAN Flight Controller Setup, pinout images |
| `dronecan/pomegranate_systems_pm.md` | DroneCAN | node | node firmware and node parameters |
| `dronecan/raccoonlab_power.md` | DroneCAN, family | node | family page (thin) |
