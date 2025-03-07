from decimal import Decimal
from typing import Dict, cast

import requests
from cachetools import TTLCache
from fastapi import HTTPException
from pydantic import BaseModel

from app.domain.shared.currency import Currency


class ExchangeRateResponse(BaseModel):
    from_currency: Currency
    to_currency: Currency
    rate: float
    converted_amount: float

class GetRatesResponse(BaseModel):
    rates: Dict[Currency, Decimal]


class RateService:
    BASE_URL = "https://api.exchangerate-api.com/v4/latest/"

    # TTLCache with a 1-hour (3600 seconds) expiration
    cache: TTLCache[Currency, Dict[str, float]] = TTLCache(maxsize=10, ttl=3600)

    def get_rate(self, from_currency: Currency, to_currency: Currency) -> float:
        if from_currency == to_currency:
            return 1.0

        if from_currency not in self.cache:
            self.cache[from_currency] = self.fetch_rates(from_currency)

        rates = self.cache[from_currency]
        to_currency_str = to_currency.name  # Convert enum to string

        if to_currency_str not in rates:
            raise HTTPException(status_code=400,
                                detail="Currency conversion not available")

        return rates[to_currency_str]

    def fetch_rates(self, base_currency: Currency) -> Dict[str, float]:
        url = f"{self.BASE_URL}{base_currency.name}"
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            data = response.json()
            return cast(Dict[str, float], data.get("rates", {}))
        except requests.RequestException as e:
            raise HTTPException(status_code=500,
                                detail=f"{e}")

    def convert_currency(self, amount: float, from_currency: Currency,
                         to_currency: Currency) -> float:
        rate = self.get_rate(from_currency, to_currency)
        return amount * rate

    def get_payment_rates(self) -> Dict[Currency, Decimal]:
        result = {
            Currency.USD: Decimal(
                self.get_rate(Currency.GEL, Currency.USD)),
            Currency.EUR: Decimal(
                self.get_rate(Currency.GEL, Currency.EUR)),
            Currency.GEL: Decimal(1.0)
        }
        return result
