"""Tests for data fetcher utility."""
import pytest
from datetime import datetime
from utils.data_fetcher import DataFetcher
from models.analytics_models import Receipt, AnalyticsFilters


class TestDataFetcher:
    """Test suite for DataFetcher."""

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
                tags=["online", "business"]
            ),
            Receipt(
                id="r4",
                user_id="user456",
                merchant="Starbucks",
                amount=6.00,
                currency="USD",
                category="Dining",
                date=datetime(2025, 1, 8),
                tags=["coffee"]
            ),
        ]

    @pytest.fixture
    def data_fetcher(self, mock_receipts):
        """Create a data fetcher with mock data."""
        fetcher = DataFetcher(data_source="mock")
        fetcher.set_mock_data(mock_receipts)
        return fetcher

    def test_fetch_receipts_basic(self, data_fetcher):
        """Test basic receipt fetching."""
        receipts = data_fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31)
        )
        assert len(receipts) == 3
        assert all(r.user_id == "user123" for r in receipts)

    def test_fetch_receipts_date_range(self, data_fetcher):
        """Test fetching receipts within a specific date range."""
        receipts = data_fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2025, 1, 8),
            end_date=datetime(2025, 1, 12)
        )
        assert len(receipts) == 1
        assert receipts[0].merchant == "Whole Foods"

    def test_fetch_receipts_with_category_filter(self, data_fetcher):
        """Test fetching receipts with category filter."""
        filters = AnalyticsFilters(categories=["Dining"])
        receipts = data_fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31),
            filters=filters
        )
        assert len(receipts) == 1
        assert receipts[0].category == "Dining"

    def test_fetch_receipts_with_merchant_filter(self, data_fetcher):
        """Test fetching receipts with merchant filter."""
        filters = AnalyticsFilters(merchants=["Starbucks"])
        receipts = data_fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31),
            filters=filters
        )
        assert len(receipts) == 1
        assert receipts[0].merchant == "Starbucks"

    def test_fetch_receipts_with_tag_filter(self, data_fetcher):
        """Test fetching receipts with tag filter."""
        filters = AnalyticsFilters(tags=["business"])
        receipts = data_fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31),
            filters=filters
        )
        assert len(receipts) == 1
        assert "business" in receipts[0].tags

    def test_fetch_receipts_with_min_amount_filter(self, data_fetcher):
        """Test fetching receipts with minimum amount filter."""
        filters = AnalyticsFilters(min_amount=50.0)
        receipts = data_fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31),
            filters=filters
        )
        assert len(receipts) == 1
        assert receipts[0].amount == 120.00

    def test_fetch_receipts_with_max_amount_filter(self, data_fetcher):
        """Test fetching receipts with maximum amount filter."""
        filters = AnalyticsFilters(max_amount=50.0)
        receipts = data_fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31),
            filters=filters
        )
        assert len(receipts) == 2
        assert all(r.amount <= 50.0 for r in receipts)

    def test_fetch_receipts_with_combined_filters(self, data_fetcher):
        """Test fetching receipts with multiple filters."""
        filters = AnalyticsFilters(
            categories=["Dining"],
            min_amount=5.0,
            max_amount=10.0
        )
        receipts = data_fetcher.fetch_receipts(
            user_id="user123",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31),
            filters=filters
        )
        assert len(receipts) == 1
        assert receipts[0].merchant == "Starbucks"

    def test_fetch_receipts_no_results(self, data_fetcher):
        """Test fetching receipts with no matching results."""
        receipts = data_fetcher.fetch_receipts(
            user_id="user999",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31)
        )
        assert len(receipts) == 0

    def test_fetch_receipts_different_user(self, data_fetcher):
        """Test fetching receipts for different user."""
        receipts = data_fetcher.fetch_receipts(
            user_id="user456",
            start_date=datetime(2025, 1, 1),
            end_date=datetime(2025, 1, 31)
        )
        assert len(receipts) == 1
        assert receipts[0].user_id == "user456"

    def test_unsupported_data_source(self):
        """Test error handling for unsupported data source."""
        fetcher = DataFetcher(data_source="invalid")
        with pytest.raises(ValueError, match="Unknown data source"):
            fetcher.fetch_receipts(
                user_id="user123",
                start_date=datetime(2025, 1, 1),
                end_date=datetime(2025, 1, 31)
            )

    def test_firebase_not_implemented(self):
        """Test that Firebase integration raises NotImplementedError."""
        fetcher = DataFetcher(data_source="firebase")
        with pytest.raises(NotImplementedError):
            fetcher.fetch_receipts(
                user_id="user123",
                start_date=datetime(2025, 1, 1),
                end_date=datetime(2025, 1, 31)
            )

    def test_postgresql_not_implemented(self):
        """Test that PostgreSQL integration raises NotImplementedError."""
        fetcher = DataFetcher(data_source="postgresql")
        with pytest.raises(NotImplementedError):
            fetcher.fetch_receipts(
                user_id="user123",
                start_date=datetime(2025, 1, 1),
                end_date=datetime(2025, 1, 31)
            )
