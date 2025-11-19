"""Tests for spending analytics service."""
import pytest
from datetime import datetime, timedelta
from services.spending_analytics import SpendingAnalytics
from utils.data_fetcher import DataFetcher
from models.analytics_models import (
    Receipt,
    AnalyticsRequest,
    AnalyticsFilters,
    GroupBy
)


class TestSpendingAnalytics:
    """Test suite for SpendingAnalytics service."""

    @pytest.fixture
    def mock_receipts(self):
        """Create mock receipts for testing."""
        return [
            Receipt(
                id="r1",
                user_id="user123",
                merchant="Starbucks",
                amount=5.50,
                currency="USD",
                category="Dining",
                date=datetime(2025, 1, 5),
                tags=["coffee"]
            ),
            Receipt(
                id="r2",
                user_id="user123",
                merchant="Whole Foods",
                amount=120.00,
                currency="USD",
                category="Groceries",
                date=datetime(2025, 1, 10),
                tags=["food"]
            ),
            Receipt(
                id="r3",
                user_id="user123",
                merchant="Amazon",
                amount=45.99,
                currency="USD",
                category="Shopping",
                date=datetime(2025, 1, 15),
                tags=["online"]
            ),
            Receipt(
                id="r4",
                user_id="user123",
                merchant="Starbucks",
                amount=6.00,
                currency="USD",
                category="Dining",
                date=datetime(2025, 1, 20),
                tags=["coffee"]
            ),
            Receipt(
                id="r5",
                user_id="user123",
                merchant="Whole Foods",
                amount=85.00,
                currency="USD",
                category="Groceries",
                date=datetime(2025, 1, 25),
                tags=["food"]
            ),
        ]

    @pytest.fixture
    def analytics_service(self, mock_receipts):
        """Create analytics service with mock data."""
        data_fetcher = DataFetcher(data_source="mock")
        data_fetcher.set_mock_data(mock_receipts)
        return SpendingAnalytics(data_fetcher)

    def test_analyze_basic(self, analytics_service):
        """Test basic analytics analysis."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics_service.analyze(request)

        assert response.summary.total_spend == 262.49
        assert response.summary.transaction_count == 5
        assert response.summary.average_transaction == 52.50

    def test_analyze_summary_top_category(self, analytics_service):
        """Test that summary correctly identifies top category."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics_service.analyze(request)

        assert response.summary.top_category == "Groceries"

    def test_analyze_summary_top_merchant(self, analytics_service):
        """Test that summary correctly identifies top merchant."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics_service.analyze(request)

        assert response.summary.top_merchant == "Whole Foods"

    def test_analyze_with_category_filter(self, analytics_service):
        """Test analysis with category filter."""
        filters = AnalyticsFilters(categories=["Dining"])
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31),
            filters=filters
        )
        response = analytics_service.analyze(request)

        assert response.summary.transaction_count == 2
        assert response.summary.total_spend == 11.50

    def test_analyze_time_series_by_day(self, analytics_service):
        """Test time series grouping by day."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31),
            groupBy=GroupBy.DAY
        )
        response = analytics_service.analyze(request)

        assert len(response.time_series) == 5
        assert response.time_series[0].date == "2025-01-05"
        assert response.time_series[0].amount == 5.50
        assert response.time_series[0].count == 1

    def test_analyze_time_series_by_week(self, analytics_service):
        """Test time series grouping by week."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31),
            groupBy=GroupBy.WEEK
        )
        response = analytics_service.analyze(request)

        # Should have fewer points than daily
        assert len(response.time_series) <= 5

    def test_analyze_time_series_by_month(self, analytics_service):
        """Test time series grouping by month."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31),
            groupBy=GroupBy.MONTH
        )
        response = analytics_service.analyze(request)

        assert len(response.time_series) == 1
        assert response.time_series[0].date == "2025-01"
        assert response.time_series[0].amount == 262.49
        assert response.time_series[0].count == 5

    def test_analyze_category_breakdown(self, analytics_service):
        """Test category breakdown calculation."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics_service.analyze(request)

        assert "Groceries" in response.by_category
        assert "Dining" in response.by_category
        assert "Shopping" in response.by_category

        groceries = response.by_category["Groceries"]
        assert groceries.amount == 205.00
        assert groceries.count == 2

    def test_analyze_category_breakdown_percentages(self, analytics_service):
        """Test that category breakdown percentages sum to ~100%."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics_service.analyze(request)

        total_percent = sum(cat.percent for cat in response.by_category.values())
        assert 99.0 <= total_percent <= 101.0  # Allow for rounding

    def test_analyze_empty_results(self, analytics_service):
        """Test analysis with no matching receipts."""
        request = AnalyticsRequest(
            userId="user999",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics_service.analyze(request)

        assert response.summary.total_spend == 0.0
        assert response.summary.transaction_count == 0
        assert response.summary.average_transaction == 0.0
        assert response.summary.top_category is None
        assert response.summary.top_merchant is None
        assert len(response.time_series) == 0
        assert len(response.by_category) == 0

    def test_get_spending_by_merchant(self, analytics_service):
        """Test getting spending breakdown by merchant."""
        result = analytics_service.get_spending_by_merchant(
            user_id="user123",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31)
        )

        assert "Whole Foods" in result
        assert "Starbucks" in result
        assert "Amazon" in result
        assert result["Whole Foods"] == 205.00
        assert result["Starbucks"] == 11.50

    def test_compare_periods(self, analytics_service):
        """Test comparing spending between two periods."""
        result = analytics_service.compare_periods(
            user_id="user123",
            period1_start=datetime(2025, 1, 1),
            period1_end=datetime(2025, 1, 15),
            period2_start=datetime(2025, 1, 16),
            period2_end=datetime(2025, 1, 31)
        )

        assert "period1_total" in result
        assert "period2_total" in result
        assert "change" in result
        assert "percent_change" in result

        # Period 1: r1 (5.50) + r2 (120.00) + r3 (45.99) = 171.49
        # Period 2: r4 (6.00) + r5 (85.00) = 91.00
        assert result["period1_total"] == 171.49
        assert result["period2_total"] == 91.00

    def test_compare_periods_percent_change(self, analytics_service):
        """Test percent change calculation in period comparison."""
        result = analytics_service.compare_periods(
            user_id="user123",
            period1_start=datetime(2025, 1, 1),
            period1_end=datetime(2025, 1, 15),
            period2_start=datetime(2025, 1, 16),
            period2_end=datetime(2025, 1, 31)
        )

        change = result["period2_total"] - result["period1_total"]
        expected_percent = (change / result["period1_total"]) * 100

        assert abs(result["percent_change"] - round(expected_percent, 2)) < 0.01

    def test_calculate_summary_rounding(self, analytics_service):
        """Test that summary values are properly rounded."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31)
        )
        response = analytics_service.analyze(request)

        # Check that values are rounded to 2 decimal places
        assert response.summary.total_spend == round(response.summary.total_spend, 2)
        assert response.summary.average_transaction == round(response.summary.average_transaction, 2)

    def test_time_series_sorted_by_date(self, analytics_service):
        """Test that time series is sorted chronologically."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31),
            groupBy=GroupBy.DAY
        )
        response = analytics_service.analyze(request)

        dates = [point.date for point in response.time_series]
        assert dates == sorted(dates)

    def test_get_time_key_day(self, analytics_service):
        """Test time key generation for day grouping."""
        date = datetime(2025, 1, 15, 14, 30)
        key = analytics_service._get_time_key(date, GroupBy.DAY)
        assert key == "2025-01-15"

    def test_get_time_key_week(self, analytics_service):
        """Test time key generation for week grouping."""
        # Jan 15, 2025 is a Wednesday
        # Should return Monday Jan 13, 2025
        date = datetime(2025, 1, 15)
        key = analytics_service._get_time_key(date, GroupBy.WEEK)
        monday = date - timedelta(days=date.weekday())
        expected = monday.strftime("%Y-%m-%d")
        assert key == expected

    def test_get_time_key_month(self, analytics_service):
        """Test time key generation for month grouping."""
        date = datetime(2025, 1, 15)
        key = analytics_service._get_time_key(date, GroupBy.MONTH)
        assert key == "2025-01"

    def test_analyze_with_date_range_filter(self, analytics_service):
        """Test analysis within a specific date range."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 10),
            endDate=datetime(2025, 1, 20)
        )
        response = analytics_service.analyze(request)

        # Should include r2, r3, r4
        assert response.summary.transaction_count == 3

    def test_compare_periods_with_zero_period1(self, analytics_service):
        """Test period comparison when period 1 has zero spending."""
        result = analytics_service.compare_periods(
            user_id="user999",  # Non-existent user
            period1_start=datetime(2025, 1, 1),
            period1_end=datetime(2025, 1, 15),
            period2_start=datetime(2025, 1, 16),
            period2_end=datetime(2025, 1, 31)
        )

        assert result["period1_total"] == 0.0
        assert result["period2_total"] == 0.0
        assert result["percent_change"] == 0.0
