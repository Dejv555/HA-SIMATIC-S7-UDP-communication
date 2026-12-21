"""Stazeni nastaveni: signaly jsou i ve forme textu pro vlozeni do Konfigurovat."""
from homeassistant.components.diagnostics import async_redact_data

from .const import DOMAIN, format_signals

TO_REDACT = {"host"}


async def async_get_config_entry_diagnostics(hass, entry):
    hub = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    signals = entry.options.get("signals", [])
    return {
        "data": async_redact_data(dict(entry.data), TO_REDACT),
        "signals": signals,
        "signals_text": format_signals(signals),
        "state": {"available": hub.available, "states": f"{hub.states:032x}"} if hub else None,
    }
