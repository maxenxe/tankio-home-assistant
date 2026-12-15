"""Tankio cloud integration."""
from datetime import timedelta
import logging

from homeassistant.const import Platform
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import ApiError, InvalidKey, RateLimited, fetch_snapshot

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass, entry):
    session = async_get_clientsession(hass)

    async def update():
        try:
            account, tanks = await fetch_snapshot(session, entry.data["api_key"])
        except InvalidKey as err:
            raise ConfigEntryAuthFailed("Tankio key revoked") from err
        except RateLimited as err:
            raise UpdateFailed("Tankio rate limit", retry_after=err.seconds) from err
        except ApiError as err:
            raise UpdateFailed(str(err)) from err
        if account != entry.unique_id:
            raise ConfigEntryAuthFailed("Tankio account changed")
        return tanks

    coordinator = DataUpdateCoordinator(
        hass, logging.getLogger(__name__), config_entry=entry, name="Tankio",
        update_method=update, update_interval=timedelta(minutes=5), always_update=False,
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
