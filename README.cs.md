# Simatic S7 UDP pro Home Assistant

*English: [README.md](README.md)*

[![Přidat do HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Dejv555&repository=HA-SIMATIC-S7-UDP-communication&category=integration)
[![Přidat integraci](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=s7_udp)

<img src="https://raw.githubusercontent.com/Dejv555/HA-SIMATIC-S7-UDP-communication/main/custom_components/s7_udp/brand/icon@2x.png" width="96" align="right" alt="ikona">

Jednoduchá obousměrná komunikace mezi **Simatic S7-1200** a **Home Assistantem** po UDP.
PLC pošle stav jen **při změně** (HA nic nevyčítá dokola) a Home Assistant může v PLC měnit světla
a další signály. V PLC zabere jediný malý blok bez MQTT.

![Přehled](https://raw.githubusercontent.com/Dejv555/HA-SIMATIC-S7-UDP-communication/main/docs/overview.png)

## Vlastnosti

- až **128 signálů** (bitů), číslo bitu je stejné v PLC i v HA
- typy: `light`, `switch`, `binary_sensor`, `button`
- potvrzování a opakování ztracených paketů, kontrolní zpráva, automatické obnovení po STOP → RUN
- nastavení celé v uživatelském rozhraní (bez yaml), včetně změny IP adresy a portů
- seznam signálů je prostý text: zkopíruješ ho ven (export) nebo vložíš dovnitř (import)

## Instalace

**Marketplace v Home Assistantu:** Nastavení → Marketplace → přidej vlastní repozitář odkazem
`https://github.com/Dejv555/HA-SIMATIC-S7-UDP-communication` → nainstaluj **Simatic S7 UDP** (HA řekne, zda je potřeba restart).
Ve výchozím nastavení se instalují stabilní vydání, proto je každá verze na GitHubu jako release.
**HACS:** ⋮ → Vlastní repozitáře → `https://github.com/Dejv555/HA-SIMATIC-S7-UDP-communication` (kategorie Integrace)
→ stáhnout **Simatic S7 UDP** → restart HA → **Nastavení → Zařízení a služby → Přidat integraci → Simatic S7 UDP**
(zadej IP adresu PLC, ne název, a porty).
**Ručně:** složku `custom_components/s7_udp` zkopíruj do `/config/custom_components/`.

## Signály

Na integraci klikni na **Konfigurovat** a napiš jeden řádek na signál:

```
bit; typ; název; [device_class]
0; light; Kuchyň
10; binary_sensor; PIR chodba; motion
20; switch; Potvrzení z HA
21; button; Reset alarmu
```

| Typ | Směr | Použití |
|---|---|---|
| `light`, `switch` | oba směry | světlo se stavem z PLC, potvrzovací bit z HA |
| `binary_sensor` | PLC → HA | čidla (PIR), stavy |
| `button` | HA → PLC | impuls 0,3 s (PLC si bit po zpracování vynuluje) |

Stejný text je ve staženém souboru **Stáhnout diagnostiku** (`signals_text`). IP adresu nebo porty změníš přes **Znovu nakonfigurovat**.

## PLC (TIA Portal)

1. Vytvoř globální DB `DB_Ha` s polem `bits : Array[0..127] of Bool`.
2. **External source files** → přidej `plc/FB_HaUdp.scl` → **Generate blocks from source**.
3. V OB1 zavolej blok každý cyklus podle `plc/Priklad_volani_v_OB1.scl`
   (kopie vstupů do `DB_Ha.bits` před blokem, zpět po bloku, `firstScan := "FirstScan"`).

Výchozí spojení: ID `16#100`, port PLC `2000`, port HA `2001` (vstupy bloku `connId`, `localPort`, `haPort`).
`FB_HaUdp.scl` je v kódování UTF-8 s BOM a CRLF, jak ho TIA Portal očekává.

## Omezení

- Jedno PLC na položku integrace, jen logické hodnoty.
- UDP není šifrované ani ověřené, používej jen v domácí síti.
- Ikona se v HA zobrazuje od verze 2026.3.

Hlášení chyb: [issues](https://github.com/Dejv555/HA-SIMATIC-S7-UDP-communication/issues). Licence: MIT
