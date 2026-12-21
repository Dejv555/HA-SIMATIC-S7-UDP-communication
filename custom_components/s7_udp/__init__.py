"""Simatic S7 UDP - signaly PLC <-> HA, stavy chodi jen pri zmene."""
from homeassistant.exceptions import ConfigEntryNotReady

from .const import DOMAIN, PLATFORMS
from .hub import S7Hub


async def async_setup_entry(hass, entry):
    hub = S7Hub(entry.data["host"], entry.data["port"], entry.data["timeout"])
    try:
        await hub.start(entry.data["listen_port"])
    except OSError as err:
        raise ConfigEntryNotReady(f"UDP port {entry.data['listen_port']}: {err}") from err
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = hub
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_options_updated))
    return True


async def _options_updated(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        await hass.data[DOMAIN].pop(entry.entry_id).async_stop()
    return ok
