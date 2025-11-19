"""Currency conversion utilities."""
from typing import Dict, Optional
from datetime import datetime


class CurrencyConverter:
    """Handles currency conversion with exchange rates."""

    def __init__(self):
        """Initialize currency converter."""
        # Mock exchange rates (USD as base)
        self._exchange_rates: Dict[str, float] = {
            "USD": 1.0,
            "EUR": 0.85,
            "GBP": 0.73,
            "CAD": 1.25,
            "JPY": 110.0,
            "AUD": 1.35,
            "CHF": 0.92,
            "CNY": 6.45,
        }

    def convert(
        self,
        amount: float,
        from_currency: str,
        to_currency: str,
        date: Optional[datetime] = None
    ) -> float:
        """Convert amount from one currency to another.

        Args:
            amount: Amount to convert
            from_currency: Source currency code
            to_currency: Target currency code
            date: Optional date for historical rates (not yet implemented)

        Returns:
            Converted amount

        Raises:
            ValueError: If currency code is not supported
        """
        if from_currency not in self._exchange_rates:
            raise ValueError(f"Unsupported currency: {from_currency}")
        if to_currency not in self._exchange_rates:
            raise ValueError(f"Unsupported currency: {to_currency}")

        # Convert to USD first, then to target currency
        usd_amount = amount / self._exchange_rates[from_currency]
        result = usd_amount * self._exchange_rates[to_currency]

        return round(result, 2)

    def get_rate(self, from_currency: str, to_currency: str) -> float:
        """Get exchange rate between two currencies.

        Args:
            from_currency: Source currency code
            to_currency: Target currency code

        Returns:
            Exchange rate
        """
        if from_currency not in self._exchange_rates:
            raise ValueError(f"Unsupported currency: {from_currency}")
        if to_currency not in self._exchange_rates:
            raise ValueError(f"Unsupported currency: {to_currency}")

        rate = self._exchange_rates[to_currency] / self._exchange_rates[from_currency]
        return round(rate, 4)

    def set_rate(self, currency: str, rate: float) -> None:
        """Set exchange rate for a currency (for testing).

        Args:
            currency: Currency code
            rate: Exchange rate relative to USD
        """
        self._exchange_rates[currency] = rate

    def get_supported_currencies(self) -> list:
        """Get list of supported currency codes.

        Returns:
            List of currency codes
        """
        return list(self._exchange_rates.keys())
