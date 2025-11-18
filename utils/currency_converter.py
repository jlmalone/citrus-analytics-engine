from typing import Dict, Optional
from datetime import datetime, timedelta
import pandas as pd


class CurrencyConverter:
    """
    Handles multi-currency conversion with historical exchange rates.
    Uses cached rates and supports multiple base currencies.
    """

    def __init__(self, use_live_rates: bool = False):
        """
        Initialize CurrencyConverter.

        Args:
            use_live_rates: If True, fetch live rates from API (requires API key)
        """
        self.use_live_rates = use_live_rates
        self.rates_cache: Dict[str, Dict[str, float]] = {}
        self.cache_timestamp: Optional[datetime] = None
        self.cache_duration = timedelta(hours=1)

        # Default fallback rates (approximate)
        self.fallback_rates = {
            "USD": 1.0,
            "EUR": 0.92,
            "GBP": 0.79,
            "CAD": 1.36,
            "AUD": 1.53,
            "JPY": 149.50,
            "CNY": 7.24,
            "INR": 83.12,
        }

    def convert(
        self,
        amount: float,
        from_currency: str,
        to_currency: str,
        date: Optional[str] = None
    ) -> float:
        """
        Convert amount from one currency to another.

        Args:
            amount: Amount to convert
            from_currency: Source currency code (e.g., "USD")
            to_currency: Target currency code (e.g., "EUR")
            date: Optional date for historical rates (ISO format)

        Returns:
            Converted amount
        """
        if from_currency == to_currency:
            return amount

        rate = self.get_exchange_rate(from_currency, to_currency, date)
        return round(amount * rate, 2)

    def get_exchange_rate(
        self,
        from_currency: str,
        to_currency: str,
        date: Optional[str] = None
    ) -> float:
        """
        Get exchange rate between two currencies.

        Args:
            from_currency: Source currency code
            to_currency: Target currency code
            date: Optional date for historical rates

        Returns:
            Exchange rate
        """
        # Check cache first
        cache_key = f"{from_currency}_{to_currency}_{date or 'current'}"

        if self._is_cache_valid() and cache_key in self.rates_cache:
            return self.rates_cache[cache_key]

        # Fetch rate
        if self.use_live_rates and not date:
            rate = self._fetch_live_rate(from_currency, to_currency)
        elif date:
            rate = self._fetch_historical_rate(from_currency, to_currency, date)
        else:
            rate = self._get_fallback_rate(from_currency, to_currency)

        # Cache the rate
        self.rates_cache[cache_key] = rate
        self.cache_timestamp = datetime.now()

        return rate

    def _fetch_live_rate(self, from_currency: str, to_currency: str) -> float:
        """
        Fetch live exchange rate from API.
        Note: Requires API key from exchangerate-api.com or similar service.
        """
        try:
            # This would require an actual API implementation
            # For now, return fallback rate
            return self._get_fallback_rate(from_currency, to_currency)
        except Exception as e:
            print(f"Error fetching live rate: {e}")
            return self._get_fallback_rate(from_currency, to_currency)

    def _fetch_historical_rate(
        self, from_currency: str, to_currency: str, date: str
    ) -> float:
        """
        Fetch historical exchange rate for specific date.
        Note: Would require historical API access.
        """
        try:
            # This would require an actual API implementation
            # For now, return fallback rate
            return self._get_fallback_rate(from_currency, to_currency)
        except Exception as e:
            print(f"Error fetching historical rate: {e}")
            return self._get_fallback_rate(from_currency, to_currency)

    def _get_fallback_rate(self, from_currency: str, to_currency: str) -> float:
        """Get fallback exchange rate from static rates"""
        try:
            # Convert through USD as base
            from_to_usd = 1.0 / self.fallback_rates.get(from_currency, 1.0)
            usd_to_target = self.fallback_rates.get(to_currency, 1.0)
            return from_to_usd * usd_to_target
        except Exception:
            # If all else fails, return 1.0
            return 1.0

    def _is_cache_valid(self) -> bool:
        """Check if cached rates are still valid"""
        if not self.cache_timestamp:
            return False

        return datetime.now() - self.cache_timestamp < self.cache_duration

    def convert_dataframe(
        self,
        df: pd.DataFrame,
        amount_column: str,
        currency_column: str,
        target_currency: str,
        date_column: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Convert all amounts in a DataFrame to target currency.

        Args:
            df: DataFrame with transaction data
            amount_column: Name of amount column
            currency_column: Name of currency column
            target_currency: Target currency code
            date_column: Optional date column for historical rates

        Returns:
            DataFrame with converted amounts and new column 'converted_amount'
        """
        df = df.copy()

        def convert_row(row):
            date = row[date_column] if date_column else None
            return self.convert(
                row[amount_column],
                row[currency_column],
                target_currency,
                date
            )

        df['converted_amount'] = df.apply(convert_row, axis=1)
        df['converted_currency'] = target_currency

        return df

    def get_supported_currencies(self) -> list:
        """Get list of supported currency codes"""
        return list(self.fallback_rates.keys())

    def clear_cache(self):
        """Clear the rates cache"""
        self.rates_cache.clear()
        self.cache_timestamp = None
