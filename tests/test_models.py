"""Tests for analytics models."""
import pytest
from datetime import datetime
from models.analytics_models import (
    AnalyticsRequest,
    AnalyticsFilters,
    AnalyticsResponse,
    AnalyticsSummary,
    CategoryBreakdown,
    TimeSeriesPoint,
    ForecastData,
    Anomaly,
    Receipt,
    GroupBy
)


class TestAnalyticsModels:
    """Test suite for analytics models."""

    def test_analytics_request_creation(self):
        """Test creating an analytics request."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31),
            currency="USD"
        )
        assert request.user_id == "user123"
        assert request.currency == "USD"
        assert request.include_forecasts is False

    def test_analytics_request_with_filters(self):
        """Test analytics request with filters."""
        filters = AnalyticsFilters(
            categories=["Groceries", "Dining"],
            merchants=["Whole Foods"],
            min_amount=10.0,
            max_amount=100.0
        )
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31),
            filters=filters
        )
        assert request.filters.categories == ["Groceries", "Dining"]
        assert request.filters.min_amount == 10.0

    def test_analytics_request_with_group_by(self):
        """Test analytics request with groupBy parameter."""
        request = AnalyticsRequest(
            userId="user123",
            startDate=datetime(2025, 1, 1),
            endDate=datetime(2025, 1, 31),
            groupBy=GroupBy.WEEK
        )
        assert request.group_by == GroupBy.WEEK

    def test_receipt_creation(self):
        """Test creating a receipt."""
        receipt = Receipt(
            id="receipt123",
            user_id="user123",
            merchant="Starbucks",
            amount=5.50,
            currency="USD",
            category="Dining",
            date=datetime(2025, 1, 15),
            tags=["coffee", "business"]
        )
        assert receipt.merchant == "Starbucks"
        assert receipt.amount == 5.50
        assert len(receipt.tags) == 2

    def test_category_breakdown_creation(self):
        """Test creating a category breakdown."""
        breakdown = CategoryBreakdown(
            amount=500.0,
            count=20,
            percent=40.5
        )
        assert breakdown.amount == 500.0
        assert breakdown.count == 20
        assert breakdown.percent == 40.5

    def test_time_series_point_creation(self):
        """Test creating a time series point."""
        point = TimeSeriesPoint(
            date="2025-01-15",
            amount=100.0,
            count=5
        )
        assert point.date == "2025-01-15"
        assert point.amount == 100.0

    def test_analytics_summary_creation(self):
        """Test creating an analytics summary."""
        summary = AnalyticsSummary(
            totalSpend=1234.56,
            transactionCount=45,
            averageTransaction=27.43,
            topCategory="Groceries",
            topMerchant="Whole Foods"
        )
        assert summary.total_spend == 1234.56
        assert summary.transaction_count == 45
        assert summary.top_category == "Groceries"

    def test_analytics_response_creation(self):
        """Test creating a complete analytics response."""
        summary = AnalyticsSummary(
            totalSpend=1000.0,
            transactionCount=10,
            averageTransaction=100.0,
            topCategory="Groceries",
            topMerchant="Whole Foods"
        )

        time_series = [
            TimeSeriesPoint(date="2025-01-01", amount=100.0, count=2)
        ]

        by_category = {
            "Groceries": CategoryBreakdown(amount=500.0, count=5, percent=50.0)
        }

        response = AnalyticsResponse(
            summary=summary,
            timeSeries=time_series,
            byCategory=by_category
        )

        assert response.summary.total_spend == 1000.0
        assert len(response.time_series) == 1
        assert "Groceries" in response.by_category

    def test_forecast_data_creation(self):
        """Test creating forecast data."""
        forecast = ForecastData(
            nextMonth=1350.0,
            confidence=0.85
        )
        assert forecast.next_month == 1350.0
        assert forecast.confidence == 0.85

    def test_anomaly_creation(self):
        """Test creating an anomaly."""
        anomaly = Anomaly(
            date="2025-01-15",
            merchant="Luxury Store",
            amount=500.0,
            reason="3x avg"
        )
        assert anomaly.merchant == "Luxury Store"
        assert anomaly.reason == "3x avg"

    def test_group_by_enum(self):
        """Test GroupBy enum values."""
        assert GroupBy.DAY == "day"
        assert GroupBy.WEEK == "week"
        assert GroupBy.MONTH == "month"
        assert GroupBy.CATEGORY == "category"
        assert GroupBy.MERCHANT == "merchant"
