# AmiHASS 0.4

A shared Home Assistant bridge for Classic AmigaOS 3.x and 68000 or better.
AmiHASSService runs the bridge, AmiHASSPrefs manages its settings and status,
AmiHASSDashboard displays configurable tiles, and the SDK connects other
Amiga applications.

## Install

Run `Install`. Novice mode uses the standard drawers, enables boot
startup and shows the final results page. Other modes let you
choose service, Preferences and startup drawers. The results page shows where
to open Preferences to configure the server and start the service.

Enter the server URL and a long-lived access token in Server Settings, or
import the token from a text file. A trailing slash is removed; a reverse-proxy
path prefix such as `https://example.org/homeassistant` is accepted. HTTPS enables encryption automatically.
Test connection shows its result; Save works even when the server is offline.
A configured TCP/IP stack, compatible `C:curl`, CA certificates and a correct
clock are required for HTTPS communication. AmiSSL is also required when curl
uses its TLS backend. Follow [the dependency installation guide](REQUIREMENTS.txt)
for download links, installation steps, CPU requirements and connection checks.

Persistent settings are stored as local plain text in
`ENVARC:AmiHASS/AmiHASS.cfg`; the access token is kept separately in
`ENVARC:AmiHASS/AmiHASS.token`, so the settings file can be shared for support.
The service removes the boot-time RAM copies of both from `ENV:`. Existing
AmiHASS settings, including tokens stored inside older cfg files, migrate on
saving. Opening locks and covers is reserved for the Dashboard, which asks for
confirmation; General Settings > Script doors also allows it from ARexx, the
CLI and other SDK clients.
When already installed, every Installer mode offers **Update AmiHASS** or
**Uninstall AmiHASS**. Updates preserve settings and restore the previous service
state. Uninstall stops the service and offers **Keep settings** (the default) or
**Remove settings**.

Preferences includes Start/Stop controls, boot startup, polling settings,
server logs, live bridge diagnostics and About. Close discards unsaved edits;
Save saves and closes. Closing Preferences leaves a running service active.

## Device browser

Open `AmiHASSBrowser` from `SYS:Utilities/` or use **Device Browser** in
Preferences. It defaults to Devices: search by name or ID, select a device and
choose Open to browse its entities. Back returns to devices. All entities also
includes helpers and entities without a device. Type filters entities by domain.
The Room selector offers All rooms or Choose room. Choose room loads the
bridge’s room list, with Previous/Next for additional rooms; select a room and
press Select. Names are displayed, while stable room IDs filter the results.
The same selector works with shared Sample data.
Room, type and search filters work together in Browser. Dashboard selection
also supports an Area name or ID.
Previous/Next fill a screen of rows using small bridge pages; Refresh updates the catalogue. Open on an
entity shows its state and available SDK metadata through the bridge.

The browser is read-only and shares the service connection; no separate token
is needed. Start/configure the service in Preferences. To simulate devices,
choose **Sample data** in the main Preferences **Data source** selector, then **Save**.
The running bridge supplies shared sample data to every client; it never selects
sample mode automatically when the real server is unavailable.

## Dashboard

AmiHASSDashboard and its Workbench icon install directly in `SYS:Utilities/`.
Layout selects 1-4 columns and 1-6 rows (up to 24 tiles). Smaller screens page
through rows. Click an empty tile to choose a device type, filter matching
devices, select an entity and choose its click action. Sensors are read-only.
Use All / Back to browse a category's entities without selecting a device.

Edit mode changes tile clicks into editing; Done returns to normal operation.
Tile settings edit labels, actions and positions; moving swaps existing tiles.
Clear removes a tile. Resize refuses to discard occupied cells. Save stores
all pages and presets; Close offers Save, Discard or Keep Editing. In normal mode, clicking a
configured tile sends its selected action through the bridge and reads back
actual state. Sample layout provides six example tiles in Sample data mode.
Native device artwork is built into the app; no image loading is required.

Pages opens, adds and renames up to eight named dashboards. Remove a page after
clearing its tiles; at least one page remains. Each page has its own grid and
actions. Older single-page files load automatically. Only the active page is
queried, and switching pages drops its cached values.

New light and climate tiles open Controls by default. Light tiles show reported
brightness; climate tiles show the target and verified C/F unit. Controls offers
RGB presets and up to eight named saved colors, including the supplied presets.
Selecting a preset changes the draft; Set Color applies it. Save Preset adds or
replaces a color by name; Save in the Dashboard keeps it across launches.

Offline tiles retain their last successful value and show its age. Actions stay
blocked while disconnected or stale, until a successful state read. Values are
kept only in memory, scoped to the active page and selected data source.

### Undo, pages and capability checks

The main window's page selector switches directly between named dashboards.
Control-1 through Control-8 (or Right-Amiga with the number) selects a page.
Undo or Control-Z restores the previous dashboard edit, including tile deletion,
move or duplication. It does not reverse device actions. One snapshot is kept
in memory (31,760 bytes on the tested native build); cancelled edits keep the
previous snapshot. Undo after saving makes the restored layout unsaved again.

Tile editing warns when an entity belongs to the other data source and requires
Apply again to keep it. Controls still refuse mismatched sample/server targets.
The Device Browser's entity details show verified supported controls. The
Dashboard picker also offers Capabilities before selecting an entity; it reads
only that entity through the bridge.

### Read-only mode and tile options

**Layout → Read-only mode → Apply** disables all device actions in this Dashboard
and shows **READ ONLY** in the window title. Tile clicks and Details open a
read-only inspector. Layout editing remains available, and other bridge clients
keep their own controls. Use Save to persist the mode; it also travels in backups.

**Edit Tile** includes Refresh, Main reading and Show timestamp. Refresh offers
Service default, 5/10/30 seconds, 1 minute, 5 minutes or 15 minutes. The default
checks the cache every five seconds while the bridge uses its configured server
poll interval. Custom intervals request state freshness at the selected cadence;
network/scheduler delays can make updates later. Shared entities use one server
cache, so faster clients can supply newer data to slower clients. Duplicate tiles
in the same Dashboard share returned readings. Hidden pages/rows do not initiate
regular reads. Visible tiles share subscriptions; hiding tiles or closing Dashboard releases their polling leases.

Main reading offers Automatic, State, Brightness or Target temperature. Unsupported
readings say unavailable. Tile labels remain editable up to 32 characters.
Optional timestamps show when the reading was last fetched by the bridge, using
the Amiga's local clock; they are not the server's last-state-change timestamp.
Controls request a fresh reading before enabling actions.

**Layout → Templates** previews Lighting, Climate or Overview sample layouts.
Use Layout becomes available after Preview while Sample data is active; replacing
the current page requires confirmation. In Server data mode the templates are
preview-only. The other pages are preserved, and Undo can restore the replaced page.

### Backup and tile tools

Open **Layout → Backup** to export all dashboard pages, tiles and color presets
as an `.ahdash` file. Backups contain no server configuration or token. Import
validates a dashboard file and asks before replacing the draft; use **Save**
to keep the imported layout. Existing backup files require replacement confirmation.

In **Edit Tile**, choose **More...** to preview the label and click action, then
move or duplicate the tile to an empty position on any page. Occupied destinations
are refused. Changes remain part of the unsaved dashboard draft.

### Connection errors and client diagnostics

Connection tests distinguish DNS failure, rejected tokens, denied access, missing
API endpoints, redirects, timeouts, TLS/certificate problems and download storage
errors. Each has a short suggested fix. Server logs retain fixed error text and
numeric codes, never tokens or response bodies. Certificate checks remain enabled.

**Diagnostics → Export** writes a fresh `.txt` support report with app/ABI versions,
network state, connection/curl/HTTP error codes and bridge counters. It excludes
server URLs, tokens, client entity IDs and response bodies. Close cancels collection;
failed collection keeps an existing report.

In **Diagnostics**, **Clients / Totals** switches between overall bridge counters
and recent client activity. Clients show request, query, catalogue and action
counts, followed by their selected entities. The same entity can appear under
multiple clients. Activity expires after 120 seconds; this is not a process-liveness
check. Tracking is bounded to 16 recent clients and 64 client/entity selections.
Counts apply while an entry is retained; table reuse starts a new entry. HTTP
polling remains shared; client counters measure local bridge requests.

## NovaDock integration

NovaDock's HASS plugin uses the same local Exec-port SDK, without a separate
server connection or token. Its controls include brightness, RGB color and
supported climate targets. RGB and temperature inputs apply on Return; the
bridge checks capabilities, ranges and temperature steps. Shared sample devices
work across the Dashboard, NovaDock, SDK clients and ARexx scripts.

## Developers

The separate SDK download includes source, headers, a Makefile, API reference and
an independent compiled `AmiHASSExample` client. It demonstrates status,
discovery, state queries and explicit actions. Start with [SDK quickstart](SDK/README.MD).

ARexx scripts use the **AMIHASS** command port for status, discovery, queries
and supported actions. See [ARexx guide and examples](ARexx/README.MD).

The PHP project website is in [public-web](public-web/index.php); see its
README for local preview and hosting. Publication is managed separately.

## Build and test

With vbcc and the Amiga NDK configured:

```sh
make VC='vc +aos68k'
make check
```

Native application and Installer checks use Amiga Workbench.app's isolated
workflow; see [native QA](qa/README.md). Physical-device validation is pending.
See [usage](docs/USAGE.md), [SDK](docs/SDK.md) and [changelog](CHANGELOG.MD).

## Links and license

[Website](https://amihass.retrocs.org) ·
[GitHub](https://github.com/retrocs-org/amihass)

MIT. See [LICENSE.MD](LICENSE.MD) and [NOTICE](NOTICE).

Server Settings includes Automatic reconnect and Retry every: 1, 10, 15 or
30 minutes. The selector is disabled when automatic reconnect is off. Settings
are saved in AmiHASS.cfg; older cfg files default to automatic retry every
minute. An initial connection attempt is still made when the service starts.
After a failure with retries off, save settings, restart the service or run
AmiHASSService RECONNECT to try again. Failed device actions are never replayed.
Clients can distinguish a running bridge from an established Home Assistant
connection through STATUS. The service checks server reachability when idle.

Low memory mode (General Settings) defaults to off. Apply keeps the draft;
Preferences Save stores it in AmiHASS.cfg and reloads the bridge. When enabled,
the service asks AmigaOS to reclaim unused libraries after 30 seconds without
a completed request, waiting for bridge downloaders, connection tests and queued
work to finish. This is a system-wide Avail FLUSH operation: in-use libraries
remain loaded, but subsequent requests may need to reload unused libraries.
Active traffic can postpone reclamation. It reduces idle RAM, not peak HTTPS
memory. Reclamation results appear in server logs. Existing cfg files default off.

The Browser fills its visible list by combining bounded 16-record bridge pages
(up to 32 displayed records). Device names prefer the user-assigned name, then
the integration's device name. Devices without either use a representative
entity's friendly name; their registry IDs remain internal to device selection.

Device search matches all entered words, so "living room light" also finds
"Living Room 1 Light" names.

Installation and update always finish with an Installer results page, including
Novice mode. It lists the service and Preferences locations, Browser/Dashboard
Utilities drawer, boot startup status and settings drawer, plus manual setup
instructions. Updates report whether the service restarted or remained stopped.
Fresh installations offer to open Preferences after the results page. Updates leave it closed.

Dashboard Controls supports light brightness, RGB color and single-target heater/AC temperature when the entity advertises support. Changes use the shared bridge and confirmed state readback.

Server tokens are hidden by default with Show/Hide. Dashboard closing protects unsaved layouts with Save, Discard and Keep Editing.

REST polling is the default. Optional selected-entity WebSocket updates use the native worker with REST fallback; see [transport details](docs/SELECTED_UPDATES.md).

## Release packaging

See [RELEASING.md](RELEASING.md) for the build, verification, preparation and
publication workflow. The main download is `AmiHASS-0.4.lha`; the client SDK
is a separate `AmiHASS-0.4-sdk.zip`. Both include SHA-256 checksum files.

The native SDK also exposes fan speed and cover position/open/close/stop when
the selected entity advertises those features. NovaDock uses these structured
bridge controls. They also work with the shared offline sample fan and cover.
The service remains version 0.4 and its Exec message ABI remains version 1.

## Shared polling and action feedback

Dashboard subscribes to visible entities only. Clients share one cached entity
and the fastest requested polling interval (5–3600 seconds). Changing a page,
scrolling away or closing releases the old selections. SDK clients renew leases
within 120 seconds; abandoned legacy clients expire automatically. Closing a
client releases all of its selections without waiting for a server response.

Tiles show Sending, Waiting for confirmation, Confirmed or Failed. A successful
HTTP request is not treated as device confirmation: a fresh state must match the
requested value. Confirmation times out after 45 seconds; commands are not replayed.

Diagnostics cycles through Totals, Clients and RAM. RAM shows system-wide free
Fast memory, observed HTTP lows, memory after a request, idle reclamation and
largest free block. These are sampled observations; other programs affect them.
Diagnostic exports include the numeric memory counters, without credentials.

Media-player clients can read track/artist information and use advertised
Play, Pause, Previous, Next and volume controls through the same C SDK.
The shared sample player supports device-free control/readback tests.

## Locks and doors

Use Lock, Unlock or Open lock for smart locks. Open lock releases the latch
and requires the advertised OPEN feature. QUERY replies expose control.lock,
control.unlock and control.lock_open. Locks requiring a keypad code remain
read-only; PIN entry is not supported. Motorised doors use Open cover,
Close cover and Stop cover when supported. Door contact sensors are read-only.
Dashboard tiles offer these explicit actions; confirmation follows state readback.
The sample front-door lock and garage door can be controlled offline.
A lock with supported_features=0 still supports lock/unlock; it has no
latch-opening action. Bluetooth and cloud entities are separate choices.

Dashboard action choices use the selected entity's reported capabilities.
If capabilities cannot be verified, only Read only is offered. Real Unlock,
latch-open and door-open actions ask for confirmation with the device name
and entity ID. Cancel, Escape and closing the dialog send nothing. Sample
controls do not need confirmation. Door contacts display Open/Closed; lock
states remain separate. SDK and ARexx clients manage their own confirmation UI.

Offline tile edits retain a saved action when capabilities are unavailable.
Choose Keep saved action to retain it, or Read only explicitly to clear it. After a real unlock/open confirmation,
the Dashboard checks the same server, fresh state and current capabilities;
changes, cancellation or failed checks send no action. HTTP 401/403 pauses
automatic retries. Correct and save Server Settings, restart the service, or
request AMIHASS_RECONNECT to retry.

Preferences includes local dependency checks. Diagnostics shows HTTP costs and RAM. Dashboard slows background polling and supports directional tile moves.

Controls coalesce rapid value changes. Per-entity backoff keeps healthy devices responsive, and interrupted saves recover validated backups.

General Settings offers polling profiles and a background request budget. Dashboard includes sample-tested media controls and a remembered device picker. Recovered backups are explicitly marked unsaved.

### Live updates, labels and gauges

Enable **Live updates** in General Settings for selected-entity WebSocket updates.
REST is the default and fallback; Low memory mode uses REST. All clients share
one central cache. See [Selected updates](docs/SELECTED_UPDATES.md).

Use **Label** in the Device Browser or Dashboard picker alongside room, type and
search filters. Leave it empty for all labels. Sample labels: `amiga`, `lighting`,
`climate` and `media`. Labels filter discovery, not access to saved entity IDs.

For numeric sensors, choose **Gauge** under a tile’s Main reading and enter its
minimum and maximum. Stale, offline or unavailable readings have no filled bar.
Names use Amiga-compatible Latin-1 characters and readable punctuation fallbacks;
unsupported glyphs display as `?`. Transport identifiers retain their UTF-8 bytes.

### Camera snapshots

Choose a **Camera** in the Dashboard picker and set its click action to
**Snapshot**, or use **Snapshot** in the Device Browser’s camera details.
The viewer defaults to manual refresh. Optional intervals are 30 seconds,
one minute and five minutes; automatic refresh pauses while the window is
inactive and stops when it closes. Failed refreshes leave the displayed image
in place with a failure message. A snapshot is a still image, not live video.

The central service retrieves an authenticated image from Home Assistant and
shares a bounded cache between clients. No camera URL or token is passed to the
viewer. Downloads allow at most 256 KiB and images up to 640×480. The request asks
Home Assistant for 320×200; integrations that cannot return a small enough image
are rejected. Camera or image failures do not disconnect healthy devices.

JPEG and PNG need matching Amiga picture datatypes. Sample data supplies an ILBM
image and works offline. The viewer releases its image and temporary RAM files
on close; the service drops an unused snapshot cache after 30 seconds.

### Buttons, labels and camera previews

Use the Button or Input button category and choose **Press**. The Dashboard
reports **Delivered to Home Assistant** after that client’s request succeeds;
it does not invent an on/off state or claim that an automation finished.
Unavailable buttons cannot be pressed. Sample buttons are included offline.

**Choose label** opens a paged list with All labels, Previous, Next and Refresh.
Selection uses stable IDs even when names match. Labels work with room, type and
search filters. Changing data source clears the previous label selection.

For a selected camera tile, **Refresh photo** loads a small preview directly into
the tile. Clicking its Snapshot action opens the full viewer. Previews show image
age, use a compact 16-colour bitmap and refresh only on request. Up to four
previews are kept, or one in Low memory mode; full image decoding resources and
RAM files are released after each preview. Closing a page or viewer releases its
snapshot lease. Abandoned queued requests are cancelled; an already-running
bounded download may finish, but its abandoned image is discarded. Low memory
mode frees the encoded image immediately when its last client leaves.

Diagnostics has Transport and Cameras categories. Check the transport, watched
entities, connection attempts, updates, last error, image traffic, cache size and
reported decoder memory pressure. The decoder metric is an observed whole-system
Fast RAM drop, not an exact allocation measurement for one process.

Preferences includes retry timing, Reconnect now and a local installation Health Check.
Dashboard tiles show confirmed/cached age and can swap positions across pages.

Development 0.4 adds non-destructive room-page merges, per-tile camera intervals,
keyboard navigation and a connection timeline. See the [usage guide](docs/USAGE.md)
and [sample performance checks](docs/PERFORMANCE.md). Stable downloads continue
to follow published releases.

### In development: 0.4

Dashboard source binding prevents cross-server requests. New options add warm/cool
white, larger tiles, large text and clear state indicators. Complete `.ahsafe`
backups include favourites, schedules and refresh settings without credentials.
Published-release guides on the website follow the matching GitHub tag.
