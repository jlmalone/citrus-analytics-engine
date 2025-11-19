"""Data fetching utilities for receipts and transactions."""
from typing import List, Optional
from datetime import datetime
from models.analytics_models import Receipt, AnalyticsFilters


class DataFetcher:
    """Fetches receipt data from various sources."""

    def __init__(self, data_source: str = "mock"):
        """Initialize data fetcher.

        Args:
            data_source: Source of data (mock, firebase, postgresql)
        """
        self.data_source = data_source
        self._mock_data: List[Receipt] = []

    def set_mock_data(self, receipts: List[Receipt]) -> None:
        """Set mock data for testing.

        Args:
            receipts: List of receipt objects
        """
        self._mock_data = receipts

    def fetch_receipts(
        self,
        user_id: str,
        start_date: datetime,
        end_date: datetime,
        filters: Optional[AnalyticsFilters] = None
    ) -> List[Receipt]:
        """Fetch receipts for a user within a date range.

        Args:
            user_id: User identifier
            start_date: Start of date range
            end_date: End of date range
            filters: Optional filters to apply

        Returns:
            List of receipts matching criteria
        """
        if self.data_source == "mock":
            return self._fetch_mock_receipts(user_id, start_date, end_date, filters)
        elif self.data_source == "firebase":
            return self._fetch_firebase_receipts(user_id, start_date, end_date, filters)
        elif self.data_source == "postgresql":
            return self._fetch_postgresql_receipts(user_id, start_date, end_date, filters)
        else:
            raise ValueError(f"Unknown data source: {self.data_source}")

    def _fetch_mock_receipts(
        self,
        user_id: str,
        start_date: datetime,
        end_date: datetime,
        filters: Optional[AnalyticsFilters] = None
    ) -> List[Receipt]:
        """Fetch receipts from mock data."""
        results = [
            r for r in self._mock_data
            if r.user_id == user_id and start_date <= r.date <= end_date
        ]

        if filters:
            if filters.categories:
                results = [r for r in results if r.category in filters.categories]
            if filters.merchants:
                results = [r for r in results if r.merchant in filters.merchants]
            if filters.tags:
                results = [r for r in results if any(tag in r.tags for tag in filters.tags)]
            if filters.min_amount is not None:
                results = [r for r in results if r.amount >= filters.min_amount]
            if filters.max_amount is not None:
                results = [r for r in results if r.amount <= filters.max_amount]

        return results

    def _fetch_firebase_receipts(
        self,
        user_id: str,
        start_date: datetime,
        end_date: datetime,
        filters: Optional[AnalyticsFilters] = None
    ) -> List[Receipt]:
        """Fetch receipts from Firebase."""
        # TODO: Implement Firebase integration
        raise NotImplementedError("Firebase integration not yet implemented")

    def _fetch_postgresql_receipts(
        self,
        user_id: str,
        start_date: datetime,
        end_date: datetime,
        filters: Optional[AnalyticsFilters] = None
    ) -> List[Receipt]:
        """Fetch receipts from PostgreSQL."""
        # TODO: Implement PostgreSQL integration
        raise NotImplementedError("PostgreSQL integration not yet implemented")
