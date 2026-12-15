"""Read one snapshot for all tanks granted to a Tankio API key."""
import asyncio
import math

import aiohttp

URL = "https://app.tankio.be/api/v1/tanks/snapshots"


class InvalidKey(Exception):
    """The key is unknown or revoked."""


class ApiError(Exception):
    """Tankio is unavailable or returned an invalid response."""


class RateLimited(ApiError):
    def __init__(self, seconds):
        super().__init__("Tankio rate limit")
        self.seconds = seconds


async def fetch_snapshot(session, key):
    try:
        async with asyncio.timeout(15):
            async with session.get(URL, headers={"Authorization": f"Bearer {key}"},
                                   allow_redirects=False) as response:
                if response.status == 401:
                    raise InvalidKey
                if response.status == 429:
                    delay = response.headers.get("Retry-After", "")
                    raise RateLimited(int(delay) if delay.isdecimal() and len(delay) < 6 else 60)
                if response.status != 200:
                    raise ApiError(f"Tankio HTTP {response.status}")
                data = await response.json()
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        raise ApiError("Cannot read Tankio") from err
    if (not isinstance(data, dict) or not isinstance(data.get("account_id"), str)
            or not data["account_id"] or not isinstance(data.get("tanks"), list)):
        raise ApiError("Invalid snapshot")
    tanks = {}
    for tank in data["tanks"]:
        if not isinstance(tank, dict) or not isinstance(tank.get("id"), str) or not tank["id"] or tank["id"] in tanks:
            raise ApiError("Invalid tank")
        for field in ("level_percent", "level_liters", "battery_percent"):
            value = tank.get(field)
            if value is not None and (type(value) not in (int, float) or not math.isfinite(value)):
                raise ApiError("Invalid reading")
        tanks[tank["id"]] = tank
    return data["account_id"], tanks
