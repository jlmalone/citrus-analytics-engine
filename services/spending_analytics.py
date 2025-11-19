"""Spending analytics service for aggregating and analyzing receipt data."""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import statistics

from models.analytics_models import (
    Receipt,
    AnalyticsRequest,
    AnalyticsResponse,
    AnalyticsSummary,
    TimeSeriesPoint,
    CategoryBreakdown,
    GroupBy
)
from utils.data_fetcher import DataFetcher


class SpendingAnalytics:
    """Service for spending analytics and aggregations."""

    def __init__(self, data_fetcher: DataFetcher):
        """Initialize spending analytics service.

        Args:
            data_fetcher: Data fetcher instance for retrieving receipts
        """
        self.data_fetcher = data_fetcher

    def analyze(self, request: AnalyticsRequest) -> AnalyticsResponse:
        """Perform comprehensive spending analysis.

        Args:
            request: Analytics request parameters

        Returns:
            Analytics response with summary, time series, and breakdowns
        """
        # Fetch receipts
        receipts = self.data_fetcher.fetch_receipts(
            request.user_id,
            request.start_date,
            request.end_date,
            request.filters
        )

        # Calculate summary
        summary = self._calculate_summary(receipts)

        # Calculate time series
        time_series = self._calculate_time_series(
            receipts,
            request.group_by or GroupBy.DAY
        )

        # Calculate category breakdown
        by_category = self._calculate_category_breakdown(receipts)

        return AnalyticsResponse(
            summary=summary,
            time_series=time_series,
            by_category=by_category,
            forecasts=None,  # TODO: Implement forecasting
            anomalies=[]  # TODO: Implement anomaly detection
        )

    def _calculate_summary(self, receipts: List[Receipt]) -> AnalyticsSummary:
        """Calculate summary statistics.

        Args:
            receipts: List of receipts

        Returns:
            Summary statistics
        """
        if not receipts:
            return AnalyticsSummary(
                total_spend=0.0,
                transaction_count=0,
                average_transaction=0.0,
                top_category=None,
                top_merchant=None
            )

        total_spend = sum(r.amount for r in receipts)
        transaction_count = len(receipts)
        average_transaction = total_spend / transaction_count

        # Find top category
        category_totals = defaultdict(float)
        for r in receipts:
            category_totals[r.category] += r.amount
        top_category = max(category_totals.items(), key=lambda x: x[1])[0] if category_totals else None

        # Find top merchant
        merchant_totals = defaultdict(float)
        for r in receipts:
            merchant_totals[r.merchant] += r.amount
        top_merchant = max(merchant_totals.items(), key=lambda x: x[1])[0] if merchant_totals else None

        return AnalyticsSummary(
            total_spend=round(total_spend, 2),
            transaction_count=transaction_count,
            average_transaction=round(average_transaction, 2),
            top_category=top_category,
            top_merchant=top_merchant
        )

    def _calculate_time_series(
        self,
        receipts: List[Receipt],
        group_by: GroupBy
    ) -> List[TimeSeriesPoint]:
        """Calculate time series data.

        Args:
            receipts: List of receipts
            group_by: Grouping period (day, week, month)

        Returns:
            List of time series points
        """
        if not receipts:
            return []

        # Group receipts by time period
        time_groups = defaultdict(lambda: {"amount": 0.0, "count": 0})

        for receipt in receipts:
            key = self._get_time_key(receipt.date, group_by)
            time_groups[key]["amount"] += receipt.amount
            time_groups[key]["count"] += 1

        # Convert to sorted list
        result = [
            TimeSeriesPoint(
                date=date_key,
                amount=round(data["amount"], 2),
                count=data["count"]
            )
            for date_key, data in sorted(time_groups.items())
        ]

        return result

    def _get_time_key(self, date: datetime, group_by: GroupBy) -> str:
        """Get time key for grouping.

        Args:
            date: Date to convert
            group_by: Grouping period

        Returns:
            String key for grouping
        """
        if group_by == GroupBy.DAY:
            return date.strftime("%Y-%m-%d")
        elif group_by == GroupBy.WEEK:
            # Get Monday of the week
            monday = date - timedelta(days=date.weekday())
            return monday.strftime("%Y-%m-%d")
        elif group_by == GroupBy.MONTH:
            return date.strftime("%Y-%m")
        else:
            return date.strftime("%Y-%m-%d")

    def _calculate_category_breakdown(
        self,
        receipts: List[Receipt]
    ) -> Dict[str, CategoryBreakdown]:
        """Calculate breakdown by category.

        Args:
            receipts: List of receipts

        Returns:
            Dictionary mapping category to breakdown
        """
        if not receipts:
            return {}

        total_amount = sum(r.amount for r in receipts)
        category_data = defaultdict(lambda: {"amount": 0.0, "count": 0})

        for receipt in receipts:
            category_data[receipt.category]["amount"] += receipt.amount
            category_data[receipt.category]["count"] += 1

        result = {}
        for category, data in category_data.items():
            percent = (data["amount"] / total_amount * 100) if total_amount > 0 else 0
            result[category] = CategoryBreakdown(
                amount=round(data["amount"], 2),
                count=data["count"],
                percent=round(percent, 2)
            )

        return result

    def get_spending_by_merchant(
        self,
        user_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, float]:
        """Get spending breakdown by merchant.

        Args:
            user_id: User identifier
            start_date: Start date
            end_date: End date

        Returns:
            Dictionary mapping merchant to total spend
        """
        receipts = self.data_fetcher.fetch_receipts(user_id, start_date, end_date)
        merchant_totals = defaultdict(float)

        for receipt in receipts:
            merchant_totals[receipt.merchant] += receipt.amount

        return dict(merchant_totals)

    def compare_periods(
        self,
        user_id: str,
        period1_start: datetime,
        period1_end: datetime,
        period2_start: datetime,
        period2_end: datetime
    ) -> Dict[str, any]:
        """Compare spending between two periods.

        Args:
            user_id: User identifier
            period1_start: Period 1 start date
            period1_end: Period 1 end date
            period2_start: Period 2 start date
            period2_end: Period 2 end date

        Returns:
            Comparison data
        """
        receipts1 = self.data_fetcher.fetch_receipts(user_id, period1_start, period1_end)
        receipts2 = self.data_fetcher.fetch_receipts(user_id, period2_start, period2_end)

        total1 = sum(r.amount for r in receipts1)
        total2 = sum(r.amount for r in receipts2)

        change = total2 - total1
        percent_change = (change / total1 * 100) if total1 > 0 else 0

        return {
            "period1_total": round(total1, 2),
            "period2_total": round(total2, 2),
            "change": round(change, 2),
            "percent_change": round(percent_change, 2)
        }
