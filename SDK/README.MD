# AmiHASS SDK 0.4

A small C client for the central AmiHASSService on AmigaOS 3.x. Applications use
local Exec messages, never a Home Assistant token or their own HTTP connection.
The package includes the SDK source, required headers and AmiHASSExample.

## Build the independent example

From this directory, with vbcc and the Amiga NDK configured:

```
make VC='vc +aos68k'
```

Link `amihass_client.c` and `quote.c` with your app and `-lamiga`; add this
folder to your include path. Include `amihass.h`. Keep the message ABI and NDK
alignment unchanged. Initialize every `struct AmiHASSClient` to zero.

## Try it without a server

Start the service and select Sample data in AmiHASSPrefs, then Save.

```
AmiHASSExample STATUS
AmiHASSExample LIST
AmiHASSExample QUERY light.amihass_sample_living_room
AmiHASSExample ACTION light.amihass_sample_living_room "Toggle"
```

The ACTION command explicitly controls its supplied entity. In Server data
mode it can control real devices. The example reads current state first,
sends the action once, then reads bridge state again. Accepted does not mean
that a real device has already changed state. It does not auto-start the service.

## Integrate with an event loop

1. Send STATUS and check provider readiness and `item.state`. `sample` means
   simulated data; `connected` means the real server. Show the distinction.
2. Use DEVICES and scoped LIST for discovery. Pages have at most 16 records;
   use offset/total to retrieve more. Preserve entity IDs exactly.
3. Send QUERY and collect replies using `amihass_reply()` from your event loop.
   A client has at most one outstanding request. WAIT means retry the read later.
4. For a one-time read use `AMIHASS_QUERY_ONCE`. Regular QUERY renews a polling
   lease. Do not poll the whole server just to display a few readings.
5. ACTION supports the bridge's on/off/toggle and activation policy. Do not
   optimistically change the displayed device state; read it back.
6. Free each reply with FreeVec, and close the client on cancellation or exit.

See REFERENCE.md in the packaged SDK, or ../docs/SDK.md in the source repository,
for packet fields, errors, reconnect status and shared sample-mode behavior.
The Dashboard app is a larger native client example in src/dashboard.c
in the source repository: https://github.com/retrocs-org/amihass

## Recent client diagnostics

`AMIHASS_DIAGNOSTICS` with `domain="clients"` returns a paged, read-only view of
recent activity. Set `offset` for subsequent pages. ABI 1 is unchanged.

Client rows use `id`/`name` for the SDK owner name, `state` for request count,
`unit` for query count, `updated` for catalogue count and `device_class` for
action count. Selection rows follow their client, with `device_class="entity"`
and the selected entity ID in `id`. Counters are decimal strings.

Owner names must be printable and at most 19 characters. Keep an owner's name
stable and distinct per app or tile. Clients that omit owner names are not
individually tracked. The service retains at most 16 recent clients and 64
client/entity selections, with a 120-second activity window. Counts are retained
until an entry is reused. This reports activity, not live process registration.

On `STATUS`, optional `item.name` describes the last connection failure with a
suggested fix. Existing `item.state` and `status.connected` keep their meanings.

For an on-demand entity read with a custom cache-age preference, combine
`AMIHASS_QUERY_ONCE | AMIHASS_QUERY_INTERVAL(seconds)`. Accepted preferences
are 5–3600 seconds; zero retains the service default. The Dashboard offers a
small preset list and spaces its requests accordingly. Queries for the same
entity share the existing cache and downloader. `AMIHASS_QUERY_FRESH` remains
a one-time forced read; do not repeatedly resend it while awaiting a result.
Continuous legacy QUERY leases retain the service's default polling interval.
The local ABI is unchanged; custom preferences need the current service build.

## Optional fan and cover controls

QUERY metadata can contain `control.fan_speed`, `control.position`,
`control.cover_open`, `control.cover_close` and `control.cover_stop`.
Use `amihass_controls_items` and `amihass_control_allowed` before sending
`Fan speed 0..100`, `Position 0..100`, `Open cover`, `Close cover` or `Stop cover`.
Follow ACTION acceptance with QUERY readback. Unsupported or absent metadata
leaves controls unavailable. The wire message layout and ABI remain unchanged.

Fan speed requires Home Assistant SET_SPEED; cover actions require their
corresponding supported-feature flags. Locks remain read-only. Samples require
no server connection and never operate physical devices.

## Selected entity subscriptions

`amihass_subscribe(&client, "MyApp", "light.room", 5)` requests a shared polling
lease and returns a normal asynchronous QUERY-style snapshot. Read it with
`amihass_reply()`. Repeat within 120 seconds (60 seconds is recommended) to keep
the lease alive. Intervals are 5–3600 seconds; zero uses the service default.
Only explicitly selected entities are polled, once per entity at the shortest
active interval. No unsolicited event messages are sent to clients.

Use `amihass_unsubscribe(&client, "light.room")` to release one selection, or pass
NULL to release every selection on that client port. Consume the reply before
sending another request. `amihass_client_close()` also releases selections,
including when another request is still pending. If cleanup allocation fails,
the bounded lease still expires. Separate client ports remain independent.
Existing QUERY clients and QUERY_ONCE remain supported.

Catalogue calls can use `amihass_send_area()` with LIST or DEVICES. Its final
argument is an area name or ID; NULL/empty means all areas. It preserves device,
domain, search and paging arguments and never transfers an entire state catalogue.
These are additive ABI 1 operations and need the matching AmiHASSService build.

## Room catalogue

`AMIHASS_AREAS` (kind 12) lists Home Assistant rooms through the bridge. Use
`amihass_send` with an offset and optional refresh flag; other filters are unused.
Replies contain at most 16 entries, `total`, and the requested offset. Each item
has the stable room ID in `id` and display name in `name`. Repeat with later
offsets for all rooms; handle WAIT/BUSY and errors asynchronously. Pass a selected
ID to `amihass_send_area` for device/entity discovery. An empty area means all
rooms, including unassigned items. Sample mode supplies the same room catalogue
interface locally. This additive operation preserves ABI 1 and message size.

## Feature negotiation

STATUS includes optional `feature.areas`, `feature.catalogue_filters` and
`feature.subscriptions` entries in items[], each with state `1` when supported.
Missing entries mean unverified support, even when the app version is 0.3.
Check these keys before offering room/type-scoped discovery or subscriptions.
Unknown keys can be ignored. Older clients keep reading the original status
and reconnect fields. The ABI and packet size remain unchanged.

Media players expose capability-gated playback, track/artist metadata and volume.
See the Media-player controls section in the SDK reference.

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

SDK state values stay unchanged (for example off, locked, unlocked).
`amihass_display_state` supplies human-readable UI labels without changing them.

STATUS may report `auth_rejected` with connected=0 after HTTP 401/403.
Automatic polls and retries stay paused until settings reload or an explicit
AMIHASS_RECONNECT request. The message layout and ABI remain unchanged.

The service can limit background scheduler attempts per minute. Explicit fresh
queries, queued actions and action confirmations bypass that budget. Normal
queries still return cached state. The cost diagnostic domain adds numeric
background.limit, background.used and background.wait_seconds items. ABI 1 and
the message size are unchanged.

Version 0.3 adds Press delivery tickets, paged AMIHASS_LABELS, shared camera
snapshot chunks and Transport/Camera diagnostic views. See REFERENCE.md.

AMIHASS_RECONNECT retries the saved connection without clearing active client
selections or reloading configuration. AMIHASS_RELOAD applies saved settings.
STATUS retry.remaining reports seconds until an automatic retry; zero also
covers disabled retries and authentication rejection. Check the server state.

### Optional source-bound clients (0.4)

Include `source_identity.h`, derive a key with `ah_source_key(status.server, key)`
and call `amihass_client_bind(&client, key)` before reads or actions. Use `sample`
for Sample data. Keep the intended key with your layout; do not silently replace
it after a server switch. Mismatches return `AMIHASS_STALE` with
`source_mismatch`, before any device request. Close clears a client's binding;
bind again after reopening it. Up to eight bound clients per process are supported.
A binding is optional for older clients. Exec message ABI 1 and client structure
remain unchanged. Recompile SDK clients to use the new helper.

Compatible lights expose `control.white_kelvin`, `control.white_min` and
`control.white_max` metadata, in K. `White 3000` sets `color_temp_kelvin` through
light.turn_on, subject to advertised limits. An unknown current value is not a
confirmation. `amihass_control_matches` requires matching Kelvin and an on state.
The C parser accepts modern Kelvin attributes; deprecated mired attributes are
not used. See the official Home Assistant light.turn_on action documentation.

For a confirmed missing state, QUERY/SUBSCRIBE return AMIHASS_UNAVAILABLE with
item.state = AMIHASS_STATE_ENTITY_MISSING (`entity_missing`). HTTP 404 and explicit
batch missing=true use this marker; ordinary unavailable states and failed
requests do not. It is an additive ABI 1 state marker, not a new result code.
