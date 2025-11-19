"""Tests for currency converter utility."""
import pytest
from utils.currency_converter import CurrencyConverter


class TestCurrencyConverter:
    """Test suite for CurrencyConverter."""

    @pytest.fixture
    def converter(self):
        """Create a currency converter instance."""
        return CurrencyConverter()

    def test_convert_usd_to_eur(self, converter):
        """Test converting USD to EUR."""
        result = converter.convert(100.0, "USD", "EUR")
        assert result == 85.0

    def test_convert_usd_to_gbp(self, converter):
        """Test converting USD to GBP."""
        result = converter.convert(100.0, "USD", "GBP")
        assert result == 73.0

    def test_convert_eur_to_usd(self, converter):
        """Test converting EUR to USD."""
        result = converter.convert(85.0, "EUR", "USD")
        assert result == 100.0

    def test_convert_same_currency(self, converter):
        """Test converting currency to itself."""
        result = converter.convert(100.0, "USD", "USD")
        assert result == 100.0

    def test_convert_usd_to_jpy(self, converter):
        """Test converting USD to JPY."""
        result = converter.convert(100.0, "USD", "JPY")
        assert result == 11000.0

    def test_convert_with_decimals(self, converter):
        """Test converting with decimal amounts."""
        result = converter.convert(123.45, "USD", "EUR")
        expected = round(123.45 * 0.85, 2)
        assert result == expected

    def test_get_rate_usd_to_eur(self, converter):
        """Test getting exchange rate from USD to EUR."""
        rate = converter.get_rate("USD", "EUR")
        assert rate == 0.85

    def test_get_rate_eur_to_usd(self, converter):
        """Test getting exchange rate from EUR to USD."""
        rate = converter.get_rate("EUR", "USD")
        expected = round(1.0 / 0.85, 4)
        assert rate == expected

    def test_get_rate_same_currency(self, converter):
        """Test getting exchange rate for same currency."""
        rate = converter.get_rate("USD", "USD")
        assert rate == 1.0

    def test_get_supported_currencies(self, converter):
        """Test getting list of supported currencies."""
        currencies = converter.get_supported_currencies()
        assert "USD" in currencies
        assert "EUR" in currencies
        assert "GBP" in currencies
        assert "JPY" in currencies
        assert len(currencies) >= 8

    def test_set_rate(self, converter):
        """Test setting a custom exchange rate."""
        converter.set_rate("TEST", 2.0)
        result = converter.convert(100.0, "USD", "TEST")
        assert result == 200.0

    def test_convert_unsupported_from_currency(self, converter):
        """Test converting from unsupported currency raises error."""
        with pytest.raises(ValueError, match="Unsupported currency: XYZ"):
            converter.convert(100.0, "XYZ", "USD")

    def test_convert_unsupported_to_currency(self, converter):
        """Test converting to unsupported currency raises error."""
        with pytest.raises(ValueError, match="Unsupported currency: XYZ"):
            converter.convert(100.0, "USD", "XYZ")

    def test_get_rate_unsupported_from_currency(self, converter):
        """Test getting rate with unsupported from currency raises error."""
        with pytest.raises(ValueError, match="Unsupported currency: XYZ"):
            converter.get_rate("XYZ", "USD")

    def test_get_rate_unsupported_to_currency(self, converter):
        """Test getting rate with unsupported to currency raises error."""
        with pytest.raises(ValueError, match="Unsupported currency: XYZ"):
            converter.get_rate("USD", "XYZ")

    def test_convert_zero_amount(self, converter):
        """Test converting zero amount."""
        result = converter.convert(0.0, "USD", "EUR")
        assert result == 0.0

    def test_convert_negative_amount(self, converter):
        """Test converting negative amount."""
        result = converter.convert(-100.0, "USD", "EUR")
        assert result == -85.0

    def test_rounding_precision(self, converter):
        """Test that results are properly rounded to 2 decimal places."""
        result = converter.convert(100.0, "USD", "EUR")
        assert isinstance(result, float)
        # Check that result has at most 2 decimal places
        assert result == round(result, 2)

    def test_cross_currency_conversion(self, converter):
        """Test converting between two non-USD currencies."""
        result = converter.convert(100.0, "EUR", "GBP")
        # EUR to USD: 100 / 0.85 = 117.65
        # USD to GBP: 117.65 * 0.73 = 85.88
        expected = round((100.0 / 0.85) * 0.73, 2)
        assert result == expected
