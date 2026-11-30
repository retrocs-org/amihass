# AmiHASS 0.4 performance checks

From a source checkout, run `make qa` with the configured Amiga compiler, then:

```sh
python3 tools/run-performance-qa.py --output build/qa-results/performance-0.4-001
```

The runner refuses to start while another emulator is active. Add
`--wait-seconds 600` to wait for a free slot without interrupting it. It uses isolated
Amiga Workbench.app tests, with 68020 and 68030 profiles, 16 MB Fast RAM (8 MB configured Zorro III
plus the launcher’s fixed 8 MB motherboard RAM), 2 MB Chip RAM and a 640×256
screen. A guest wrapper applies temporary PAL screen preferences and checks
Workbench’s actual width and height before running each test. Emulator window
size alone is not accepted as screen-size verification. It copies the app's complete settings template and does not modify your
normal profile or installed settings. Results stay in the named output drawer.

The probe always writes Sample data settings into its disposable guest. It sends
no device action requests and requires no Home Assistant credentials. It measures:

- 100 sample device-catalogue requests after startup.
- 250 cached sample light reads.
- 20 repeated bounded camera snapshot transfers after a warm-up.
- An idle period with no new serialized HTTP bytes.

After a 20-second Workbench warm-up, each `PERF` line reports operations, elapsed Amiga ticks, tick frequency, free
Fast RAM before/minimum/after, observed peak drop, retained bytes and the bridge’s tracked allocation before/after. Each stage refuses more than 64 KiB of growth in tracked bridge allocations.
The camera stage also refuses more than 64 KiB of retained system-wide growth after warm-up. The idle stage
requires zero HTTP request bytes. The native camera fixture check separately
covers decoding and thumbnail cleanup. Sample catalogue measurements describe
the included catalogue, not a several-thousand-entity installation.

The same CPU matrix also runs compact Dashboard panels, full sample
Browser/Dashboard integration, Preferences, server editor and Diagnostics tests.
Tests that intentionally edit settings affect only the disposable guest.

The runner summarizes performance lines in `measurements.json`, including the
machine configuration. Original output remains in each result's
`profile/Installations/.../AutoRun/launch.log`; the full Dashboard self-test
writes `dashboard.log`. Use `junit.xml` for pass/fail results.

These are system-wide free-memory observations, not exact per-process memory
allocations. Emulation does not provide cycle-accurate 68020/68030 benchmarks.
Repeat on representative hardware before claiming hardware-specific speed gains.
No new hardware performance claim is made by adding this test.

For a smaller machine, keep camera refresh Manual, use a slow page profile and
limit visible tiles. Low memory mode releases idle libraries; it cannot free
libraries or images still in use. Room discovery and room merges remain bounded
to 24 entities per preview and never fetch all live states just to build a page.

## Earlier 0.4 baseline, 2026-11-29

Both profiles passed full-image transfer and memory-report consistency checks.
The UI checks verified actual 640x256 Workbench screens.

| Stage | 68020 elapsed | 68030 elapsed | Tracked bridge allocation |
| --- | --- | --- | --- |
| 100 catalogue requests | 4.26 s | 3.96 s | 80726 to 80726 bytes |
| 250 sample reads | 11.62 s | 10.00 s | 80726 to 80726 bytes |
| 20 complete snapshots | 1.68 s | 1.60 s | 84634 to 84634 bytes |
| Idle | 7.02 s | 7.00 s | 84634 to 80726 bytes |

The 3908-byte sample image cache was released during idle time. Whole-system
RAM also changed independently of those tracked blocks; these observations
do not identify the owner of other allocations or prove process-level leaks.

This earlier baseline predates the source-binding, white-temperature and tile-span
changes. Current measurements and native pass reports are listed in
`outputs/development-0.4/performance.json` and `validation.json`. Earlier failed
runs are retained separately; the Health panel failure was corrected before
the passing small-screen integration runs. These are development checks, not
a source-bound publication gate or real-hardware speed certification.

## Source-binding feature baseline, 2026-11-29

Both current service profiles passed the tracked-allocation, complete snapshot and
idle-network checks. The probe does not execute Dashboard UI code.

| Stage | 68020 elapsed | 68030 elapsed | Tracked bridge allocation |
| --- | --- | --- | --- |
| 100 catalogue requests | 4.08 s | 3.98 s | 81846 to 81846 bytes |
| 250 sample reads | 11.78 s | 9.96 s | 81846 to 81846 bytes |
| 20 complete snapshots | 1.68 s | 1.60 s | 85754 to 85754 bytes |
| Idle | 7.00 s | 7.02 s | 85754 to 81846 bytes |

Whole-system RAM varied independently during these runs. Retained system memory
is not attributed to AmiHASS; use the raw measurements alongside tracked
allocations. The final Dashboard integration additionally checks tall-tile
scrolling, large sample-camera decoding, Topaz 16 and settings restore.

## Entity repair update, 2026-11-30

Repair uses the existing selected-entity polling and paged picker. No automatic
whole-server scan is added. Performance figures above belong to the earlier
build; this update is checked with host regressions and native sample integration.
The validation report identifies the current tested binaries.
