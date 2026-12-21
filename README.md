# Simatic S7 UDP for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![Validate](https://github.com/Dejv555/HA-SIMATIC-S7-UDP-communication/actions/workflows/validate.yml/badge.svg)](https://github.com/Dejv555/HA-SIMATIC-S7-UDP-communication/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[![Add to HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Dejv555&repository=HA-SIMATIC-S7-UDP-communication&category=integration)
[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=s7_udp)

<img src="https://raw.githubusercontent.com/Dejv555/HA-SIMATIC-S7-UDP-communication/main/custom_components/s7_udp/brand/icon@2x.png" width="96" align="right" alt="Simatic S7 UDP icon">

Lightweight two-way communication between a **Simatic S7-1200** and **Home Assistant** over UDP.
The PLC pushes a state **only when it changes** (Home Assistant never polls), and Home Assistant can
change lights and other signals in the PLC. It needs one small function block in the PLC, no MQTT library.

*Česky: [README.cs.md](README.cs.md)*

![Overview](https://raw.githubusercontent.com/Dejv555/HA-SIMATIC-S7-UDP-communication/main/docs/overview.png)

## Features

- up to **128 signals** (bits); the bit number is the same in the PLC and in Home Assistant
- entity types: `light`, `switch`, `binary_sensor`, `button`
- acknowledgements and retries, heartbeat, automatic recovery after STOP → RUN
- fully configured in the UI (no YAML), including changing the PLC IP address and ports
- signal list is plain text: copy it out to export, paste it in to import

## Installation

### Home Assistant Marketplace (custom repository)

1. **Settings → Marketplace**, add a custom repository by its link:
   `https://github.com/Dejv555/HA-SIMATIC-S7-UDP-communication` (a public GitHub repository with a `hacs.json`).
2. Install **Simatic S7 UDP**; Home Assistant tells you if a restart is needed.
3. **Settings → Devices & services → Add integration → Simatic S7 UDP**. Enter the PLC IP address (an address, not a host name) and the ports.

Stable releases are installed by default, so every new version is published as a GitHub release.

### HACS (custom repository)

1. HACS → ⋮ → **Custom repositories**.
2. Add `https://github.com/Dejv555/HA-SIMATIC-S7-UDP-communication`, category **Integration** (or use the button above).
3. Download **Simatic S7 UDP** and restart Home Assistant.
4. **Settings → Devices & services → Add integration → Simatic S7 UDP**. Enter the PLC IP address (an address, not a host name) and the ports.

### Manual

Copy `custom_components/s7_udp` to `/config/custom_components/` and restart.

## Configuration

Open the integration, click **Configure** and write one line per signal:

```
bit; type; name; [device_class]
0; light; Kitchen
10; binary_sensor; Hall PIR; motion
20; switch; Acknowledge from HA
21; button; Reset alarm
```

| Type | Direction | Use |
|---|---|---|
| `light`, `switch` | both ways | light with state from the PLC, acknowledge bit from HA |
| `binary_sensor` | PLC → HA | sensors (PIR), states |
| `button` | HA → PLC | 0.3 s pulse (the PLC clears the bit after handling it) |

The same text is included in **Download diagnostics** (`signals_text`). Use **Reconfigure** to change the IP address or ports.

## PLC side (TIA Portal)

1. Create a global DB `DB_Ha` with `bits : Array[0..127] of Bool`.
2. **External source files** → add `plc/FB_HaUdp.scl` → **Generate blocks from source**.
3. Call the block in OB1 every cycle, see `plc/Priklad_volani_v_OB1.scl`
   (copy inputs into `DB_Ha.bits` before the block, copy back after it, `firstScan := "FirstScan"`).

Defaults: connection ID `16#100`, PLC port `2000`, Home Assistant port `2001`; change them with the block inputs
`connId`, `localPort`, `haPort` and the integration's "PLC port" / "Home Assistant port".
`FB_HaUdp.scl` is UTF-8 with BOM and CRLF line endings, as TIA Portal expects.

## How it works

- A bit changes in the PLC → a 20 B packet with the whole image → Home Assistant acknowledges it.
- A command from Home Assistant → a 36 B packet (bits to set and to clear) → the PLC writes them straight into
  `DB_Ha.bits` and answers with the new state. Entity state in Home Assistant follows the PLC's answer.
- After 50 s of silence Home Assistant asks the PLC for its state; after 150 s the entities become unavailable.

## Limitations

- One PLC per config entry, boolean values only.
- UDP is neither encrypted nor authenticated (only the sender IP is checked). Use it on a trusted LAN only.
- Integration icons are shown by Home Assistant 2026.3 or newer.

## Support

Bugs and ideas: [issues](https://github.com/Dejv555/HA-SIMATIC-S7-UDP-communication/issues).
When reporting, attach **Download diagnostics** and, if possible, a debug log (three dots on the integration → Enable debug logging).

License: MIT
