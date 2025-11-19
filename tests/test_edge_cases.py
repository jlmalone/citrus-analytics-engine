"""Edge case tests for the analytics engine."""
import pytest
from datetime import datetime, timedelta
from models.analytics_models import (
    Receipt,
    AnalyticsRequest,
    AnalyticsFilters,
    AnalyticsSummary
)
from utils.data_fetcher import DataFetcher
from services.spending_analytics import SpendingAnalytics
from utils.currency_converter import CurrencyConverter


class TestEdgeCases:
    """Test suite for edge cases and boundary conditions."""

    def test_date_range_end_before_start(self):
        """Test handling of invalid date range."""
        fetcher = DataFetcher(data_source="mock")
        fetcher.set_mock_data([
            Receipt(
                id="r1",
                user_id="user123",
                merchant="Test",
                amount=100.0,
                currency="USD",
                category="Test",
                date=datetime(2025, 1, 15),
                tags=[]
            )
        ])

        # End date before start date - should return no results
        receipts = fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2025, 1, 20),
            end_date=datetime(2025, 1, 10)
        )
        assert len(receipts) == 0

    def test_very_large_transaction_amount(self):
        """Test handling of very large transaction amounts."""
        converter = CurrencyConverter()
        large_amount = 999999999.99

        result = converter.convert(large_amount, "USD", "EUR")
        assert result > 0
        assert result == round(large_amount * 0.85, 2)

    def test_very_small_transaction_amount(self):
        """Test handling of very small transaction amounts."""
        converter = CurrencyConverter()
        small_amount = 0.01

        result = converter.convert(small_amount, "USD", "EUR")
        assert result >= 0
        assert result == round(small_amount * 0.85, 2)

    def test_special_characters_in_merchant_name(self):
        """Test handling of special characters in merchant names."""
        receipt = Receipt(
            id="r1",
            user_id="user123",
            merchant="McDonald's & Co. (™)",
            amount=10.0,
            currency="USD",
            category="Dining",
            date=datetime(2025, 1, 15),
            tags=[]
        )
        assert receipt.merchant == "McDonald's & Co. (™)"

    def test_unicode_in_category(self):
        """Test handling of unicode characters in categories."""
        receipt = Receipt(
            id="r1",
            user_id="user123",
            merchant="Test",
            amount=10.0,
            currency="USD",
            category="Café ☕ & Restaurant 🍔",
            date=datetime(2025, 1, 15),
            tags=[]
        )
        assert receipt.category == "Café ☕ & Restaurant 🍔"

    def test_empty_tags_list(self):
        """Test handling of empty tags list."""
        receipt = Receipt(
            id="r1",
            user_id="user123",
            merchant="Test",
            amount=10.0,
            currency="USD",
            category="Test",
            date=datetime(2025, 1, 15),
            tags=[]
        )
        assert receipt.tags == []
        assert len(receipt.tags) == 0

    def test_many_tags(self):
        """Test handling of many tags."""
        many_tags = [f"tag{i}" for i in range(100)]
        receipt = Receipt(
            id="r1",
            user_id="user123",
            merchant="Test",
            amount=10.0,
            currency="USD",
            category="Test",
            date=datetime(2025, 1, 15),
            tags=many_tags
        )
        assert len(receipt.tags) == 100

    def test_leap_year_date(self):
        """Test handling of leap year dates."""
        receipt = Receipt(
            id="r1",
            user_id="user123",
            merchant="Test",
            amount=10.0,
            currency="USD",
            category="Test",
            date=datetime(2024, 2, 29),  # Leap year
            tags=[]
        )
        assert receipt.date.month == 2
        assert receipt.date.day == 29

    def test_year_boundary_dates(self):
        """Test handling of year boundary dates."""
        fetcher = DataFetcher(data_source="mock")
        receipts = [
            Receipt(
                id="r1",
                user_id="user123",
                merchant="Test1",
                amount=100.0,
                currency="USD",
                category="Test",
                date=datetime(2024, 12, 31, 23, 59, 59),
                tags=[]
            ),
            Receipt(
                id="r2",
                user_id="user123",
                merchant="Test2",
                amount=200.0,
                currency="USD",
                category="Test",
                date=datetime(2025, 1, 1, 0, 0, 0),
                tags=[]
            ),
        ]
        fetcher.set_mock_data(receipts)

        # Query spanning year boundary
        results = fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2024, 12, 31),
            end_date=datetime(2025, 1, 1)
        )
        assert len(results) == 2

    def test_month_boundary_grouping(self):
        """Test time series grouping at month boundaries."""
        fetcher = DataFetcher(data_source="mock")
        receipts = [
            Receipt(
                id="r1",
                user_id="user123",
                merchant="Test",
                amount=100.0,
                currency="USD",
                category="Test",
                date=datetime(2025, 1, 31),
                tags=[]
            ),
            Receipt(
                id="r2",
                user_id="user123",
                merchant="Test",
                amount=200.0,
                currency="USD",
                category="Test",
                date=datetime(2025, 2, 1),
                tags=[]
            ),
        ]
        fetcher.set_mock_data(receipts)
        analytics = SpendingAnalytics(fetcher)

        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 2, 28),
            groupBy="month"
        )
        response = analytics.analyze(request)

        assert len(response.time_series) == 2
        assert response.time_series[0].date == "2025-01"
        assert response.time_series[1].date == "2025-02"

    def test_single_receipt_analytics(self):
        """Test analytics with only one receipt."""
        fetcher = DataFetcher(data_source="mock")
        fetcher.set_mock_data([
            Receipt(
                id="r1",
                user_id="user123",
                merchant="Test",
                amount=50.0,
                currency="USD",
                category="Test",
                date=datetime(2025, 1, 15),
                tags=[]
            )
        ])
        analytics = SpendingAnalytics(fetcher)

        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics.analyze(request)

        assert response.summary.total_spend == 50.0
        assert response.summary.transaction_count == 1
        assert response.summary.average_transaction == 50.0
        assert len(response.by_category) == 1

    def test_identical_amounts(self):
        """Test analytics with all identical amounts."""
        fetcher = DataFetcher(data_source="mock")
        receipts = [
            Receipt(
                id=f"r{i}",
                user_id="user123",
                merchant=f"Merchant{i}",
                amount=100.0,
                currency="USD",
                category="Test",
                date=datetime(2025, 1, i+1),
                tags=[]
            )
            for i in range(5)
        ]
        fetcher.set_mock_data(receipts)
        analytics = SpendingAnalytics(fetcher)

        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics.analyze(request)

        assert response.summary.total_spend == 500.0
        assert response.summary.average_transaction == 100.0

    def test_negative_amount_currency_conversion(self):
        """Test currency conversion with negative amounts (refunds)."""
        converter = CurrencyConverter()
        result = converter.convert(-50.0, "USD", "EUR")
        assert result == -42.50

    def test_floating_point_precision(self):
        """Test floating point precision in calculations."""
        fetcher = DataFetcher(data_source="mock")
        receipts = [
            Receipt(
                id=f"r{i}",
                user_id="user123",
                merchant="Test",
                amount=0.33,  # Repeating decimal
                currency="USD",
                category="Test",
                date=datetime(2025, 1, i+1),
                tags=[]
            )
            for i in range(3)
        ]
        fetcher.set_mock_data(receipts)
        analytics = SpendingAnalytics(fetcher)

        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics.analyze(request)

        # Should be properly rounded
        assert response.summary.total_spend == 0.99
        assert response.summary.total_spend == round(response.summary.total_spend, 2)

    def test_filter_with_empty_list(self):
        """Test filtering with empty filter lists."""
        fetcher = DataFetcher(data_source="mock")
        fetcher.set_mock_data([
            Receipt(
                id="r1",
                user_id="user123",
                merchant="Test",
                amount=100.0,
                currency="USD",
                category="Test",
                date=datetime(2025, 1, 15),
                tags=[]
            )
        ])

        filters = AnalyticsFilters(categories=[], merchants=[], tags=[])
        receipts = fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31),
            filters=filters
        )
        # Empty filter lists should not filter anything
        assert len(receipts) == 1

    def test_multiple_receipts_same_timestamp(self):
        """Test handling of multiple receipts with exact same timestamp."""
        fetcher = DataFetcher(data_source="mock")
        same_time = datetime(2025, 1, 15, 12, 0, 0)
        receipts = [
            Receipt(
                id=f"r{i}",
                user_id="user123",
                merchant=f"Merchant{i}",
                amount=100.0 * i,
                currency="USD",
                category="Test",
                date=same_time,
                tags=[]
            )
            for i in range(1, 4)
        ]
        fetcher.set_mock_data(receipts)
        analytics = SpendingAnalytics(fetcher)

        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31),
            groupBy="day"
        )
        response = analytics.analyze(request)

        # All should be grouped into same day
        assert len(response.time_series) == 1
        assert response.time_series[0].count == 3
        assert response.time_series[0].amount == 600.0

    def test_week_grouping_monday_start(self):
        """Test that week grouping starts on Monday."""
        fetcher = DataFetcher(data_source="mock")
        # Jan 15, 2025 is a Wednesday
        wednesday = datetime(2025, 1, 15)
        fetcher.set_mock_data([
            Receipt(
                id="r1",
                user_id="user123",
                merchant="Test",
                amount=100.0,
                currency="USD",
                category="Test",
                date=wednesday,
                tags=[]
            )
        ])
        analytics = SpendingAnalytics(fetcher)

        # Get the Monday of that week (Jan 13, 2025)
        expected_monday = wednesday - timedelta(days=wednesday.weekday())
        expected_key = expected_monday.strftime("%Y-%m-%d")

        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31),
            groupBy="week"
        )
        response = analytics.analyze(request)

        assert len(response.time_series) == 1
        assert response.time_series[0].date == expected_key

    def test_user_id_with_special_characters(self):
        """Test handling of user IDs with special characters."""
        user_id = "user@email.com"
        receipt = Receipt(
            id="r1",
            user_id=user_id,
            merchant="Test",
            amount=100.0,
            currency="USD",
            category="Test",
            date=datetime(2025, 1, 15),
            tags=[]
        )
        assert receipt.user_id == user_id

    def test_long_merchant_name(self):
        """Test handling of very long merchant names."""
        long_name = "A" * 500
        receipt = Receipt(
            id="r1",
            user_id="user123",
            merchant=long_name,
            amount=100.0,
            currency="USD",
            category="Test",
            date=datetime(2025, 1, 15),
            tags=[]
        )
        assert len(receipt.merchant) == 500

    def test_category_breakdown_single_category(self):
        """Test category breakdown with only one category."""
        fetcher = DataFetcher(data_source="mock")
        receipts = [
            Receipt(
                id=f"r{i}",
                user_id="user123",
                merchant=f"Merchant{i}",
                amount=100.0,
                currency="USD",
                category="SameCategory",
                date=datetime(2025, 1, i+1),
                tags=[]
            )
            for i in range(5)
        ]
        fetcher.set_mock_data(receipts)
        analytics = SpendingAnalytics(fetcher)

        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics.analyze(request)

        assert len(response.by_category) == 1
        assert "SameCategory" in response.by_category
        assert response.by_category["SameCategory"].percent == 100.0

    def test_period_comparison_equal_periods(self):
        """Test period comparison with identical data."""
        fetcher = DataFetcher(data_source="mock")
        fetcher.set_mock_data([
            Receipt(
                id="r1",
                user_id="user123",
                merchant="Test",
                amount=100.0,
                currency="USD",
                category="Test",
                date=datetime(2025, 1, 15),
                tags=[]
            ),
            Receipt(
                id="r2",
                user_id="user123",
                merchant="Test",
                amount=100.0,
                currency="USD",
                category="Test",
                date=datetime(2025, 2, 15),
                tags=[]
            ),
        ])
        analytics = SpendingAnalytics(fetcher)

        result = analytics.compare_periods(
            user_id="user123",
            period1_start=datetime(2025, 1, 1),
            period1_end=datetime(2025, 1, 31),
            period2_start=datetime(2025, 2, 1),
            period2_end=datetime(2025, 2, 28)
        )

        assert result["period1_total"] == 100.0
        assert result["period2_total"] == 100.0
        assert result["change"] == 0.0
        assert result["percent_change"] == 0.0
