from __future__ import annotations

from dataclasses import dataclass

import httpx


class CoinGeckoError(RuntimeError):
    pass


@dataclass(frozen=True)
class CoinGeckoClient:
    base_url: str = "https://api.coingecko.com/api/v3"
    timeout_s: float = 10.0

    async def get_price(self, coin_id: str, vs_currency: str = "usd") -> float:
        coin_id = coin_id.strip()
        vs_currency = vs_currency.strip().lower()
        if not coin_id:
            raise CoinGeckoError("coin_id is empty")
        if not vs_currency:
            raise CoinGeckoError("vs_currency is empty")

        url = f"{self.base_url}/simple/price"
        params = {"ids": coin_id, "vs_currencies": vs_currency}
        async with httpx.AsyncClient(timeout=self.timeout_s) as client:
            r = await client.get(url, params=params)
            if r.status_code >= 400:
                raise CoinGeckoError(f"CoinGecko returned HTTP {r.status_code}")
            data = r.json()

        return _extract_price(data, coin_id, vs_currency)

    def get_price_sync(self, coin_id: str, vs_currency: str = "usd") -> float:
        coin_id = coin_id.strip()
        vs_currency = vs_currency.strip().lower()
        if not coin_id:
            raise CoinGeckoError("coin_id is empty")
        if not vs_currency:
            raise CoinGeckoError("vs_currency is empty")

        url = f"{self.base_url}/simple/price"
        params = {"ids": coin_id, "vs_currencies": vs_currency}
        with httpx.Client(timeout=self.timeout_s) as client:
            r = client.get(url, params=params)
            if r.status_code >= 400:
                raise CoinGeckoError(f"CoinGecko returned HTTP {r.status_code}")
            data = r.json()

        return _extract_price(data, coin_id, vs_currency)


def _extract_price(data: dict, coin_id: str, vs_currency: str) -> float:
    try:
        value = data[coin_id][vs_currency]
    except Exception as e:  # noqa: BLE001
        raise CoinGeckoError("price not found in response") from e

    try:
        return float(value)
    except Exception as e:  # noqa: BLE001
        raise CoinGeckoError("invalid price value") from e

