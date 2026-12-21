DOMAIN = "s7_udp"
TYPES = ["light", "switch", "binary_sensor", "button"]
PLATFORMS = TYPES
MAX_BIT = 127


def parse_signals(text):
    """Radky 'bit; typ; nazev; [device_class]'. Vraci (seznam, chyba)."""
    signals, seen = [], set()
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        part = [p.strip() for p in line.split(";")]
        if len(part) < 3 or len(part) > 4:
            return None, f"řádek {no}: očekávám 'bit; typ; název'"
        try:
            bit = int(part[0])
        except ValueError:
            return None, f"řádek {no}: bit musí být číslo"
        if not 0 <= bit <= MAX_BIT:
            return None, f"řádek {no}: bit musí být 0 až {MAX_BIT}"
        if part[1] not in TYPES:
            return None, f"řádek {no}: typ musí být {', '.join(TYPES)}"
        if not part[2]:
            return None, f"řádek {no}: chybí název"
        if (bit, part[1]) in seen:
            return None, f"řádek {no}: bit {bit} je už použitý u typu {part[1]}"
        seen.add((bit, part[1]))
        item = {"bit": bit, "type": part[1], "name": part[2]}
        if len(part) == 4 and part[3]:
            item["device_class"] = part[3]
        signals.append(item)
    return signals, None


def format_signals(signals):
    lines = []
    for s in sorted(signals, key=lambda x: (x["bit"], x["type"])):
        row = f'{s["bit"]}; {s["type"]}; {s["name"]}'
        if s.get("device_class"):
            row += f'; {s["device_class"]}'
        lines.append(row)
    return "\n".join(lines)
