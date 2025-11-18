from typing import Dict, List, Any, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from utils.data_fetcher import DataFetcher
from utils.currency_converter import CurrencyConverter
from models.analytics_models import (
    AnalyticsRequest,
    Summary,
    TimeSeriesData,
    CategoryBreakdown,
    SpendingSummaryResponse,
    SpendingByCategoryResponse,
    SpendingByMerchantResponse,
    SpendingTrendResponse,
    SpendingComparisonResponse,
    MerchantData,
    PeriodComparison,
)


class SpendingAnalyticsService:
    """
    Core service for spending analytics.
    Handles aggregation, filtering, and analysis of transaction data.
    """

    def __init__(self, data_source: str = "mock"):
        """
        Initialize SpendingAnalyticsService.

        Args:
            data_source: Data source type ("firebase", "postgres", "mock")
        """
        self.data_fetcher = DataFetcher(data_source)
        self.currency_converter = CurrencyConverter()

    def get_spending_summary(
        self, request: AnalyticsRequest
    ) -> SpendingSummaryResponse:
        """
        Get comprehensive spending summary.

        Args:
            request: Analytics request with filters and parameters

        Returns:
            SpendingSummaryResponse with summary, time series, and breakdowns
        """
        # Fetch transaction data
        df = self.data_fetcher.fetch_transactions(
            user_id=request.userId,
            start_date=request.startDate,
            end_date=request.endDate,
            filters=request.filters.dict() if request.filters else None
        )

        if df.empty:
            return self._empty_response()

        # Convert currencies if needed
        if 'currency' in df.columns:
            df = self.currency_converter.convert_dataframe(
                df, 'amount', 'currency', request.currency, 'date'
            )
            amount_col = 'converted_amount'
        else:
            amount_col = 'amount'

        # Calculate summary
        summary = self._calculate_summary(df, amount_col)

        # Generate time series
        time_series = self._generate_time_series(
            df, amount_col, request.groupBy or "day"
        )

        # Calculate category breakdown
        by_category = self._calculate_category_breakdown(df, amount_col)

        return SpendingSummaryResponse(
            summary=summary,
            timeSeries=time_series,
            byCategory=by_category,
            forecasts=None,  # Would be added by predictive service
            anomalies=None   # Would be added by predictive service
        )

    def get_spending_by_category(
        self, request: AnalyticsRequest
    ) -> SpendingByCategoryResponse:
        """
        Get spending breakdown by category.

        Args:
            request: Analytics request

        Returns:
            SpendingByCategoryResponse
        """
        df = self.data_fetcher.fetch_transactions(
            user_id=request.userId,
            start_date=request.startDate,
            end_date=request.endDate,
            filters=request.filters.dict() if request.filters else None
        )

        if df.empty:
            return SpendingByCategoryResponse(
                categories={}, totalSpend=0.0, topCategory=""
            )

        # Convert currencies
        if 'currency' in df.columns:
            df = self.currency_converter.convert_dataframe(
                df, 'amount', 'currency', request.currency, 'date'
            )
            amount_col = 'converted_amount'
        else:
            amount_col = 'amount'

        categories = self._calculate_category_breakdown(df, amount_col)
        total_spend = df[amount_col].sum()

        top_category = max(
            categories.items(), key=lambda x: x[1]['amount']
        )[0] if categories else ""

        return SpendingByCategoryResponse(
            categories=categories,
            totalSpend=round(total_spend, 2),
            topCategory=top_category
        )

    def get_spending_by_merchant(
        self, request: AnalyticsRequest
    ) -> SpendingByMerchantResponse:
        """
        Get spending breakdown by merchant.

        Args:
            request: Analytics request

        Returns:
            SpendingByMerchantResponse
        """
        df = self.data_fetcher.fetch_transactions(
            user_id=request.userId,
            start_date=request.startDate,
            end_date=request.endDate,
            filters=request.filters.dict() if request.filters else None
        )

        if df.empty:
            return SpendingByMerchantResponse(
                merchants={}, totalSpend=0.0, topMerchant=""
            )

        # Convert currencies
        if 'currency' in df.columns:
            df = self.currency_converter.convert_dataframe(
                df, 'amount', 'currency', request.currency, 'date'
            )
            amount_col = 'converted_amount'
        else:
            amount_col = 'amount'

        # Group by merchant
        merchant_stats = {}
        for merchant, group in df.groupby('merchant'):
            merchant_stats[merchant] = {
                'totalSpend': round(group[amount_col].sum(), 2),
                'transactionCount': len(group),
                'averageTransaction': round(group[amount_col].mean(), 2),
                'firstPurchase': group['date'].min(),
                'lastPurchase': group['date'].max(),
            }

        total_spend = df[amount_col].sum()
        top_merchant = max(
            merchant_stats.items(), key=lambda x: x[1]['totalSpend']
        )[0] if merchant_stats else ""

        return SpendingByMerchantResponse(
            merchants=merchant_stats,
            totalSpend=round(total_spend, 2),
            topMerchant=top_merchant
        )

    def get_spending_trend(
        self, request: AnalyticsRequest
    ) -> SpendingTrendResponse:
        """
        Get spending trend analysis.

        Args:
            request: Analytics request

        Returns:
            SpendingTrendResponse with trend direction and percent change
        """
        df = self.data_fetcher.fetch_transactions(
            user_id=request.userId,
            start_date=request.startDate,
            end_date=request.endDate,
            filters=request.filters.dict() if request.filters else None
        )

        if df.empty:
            return SpendingTrendResponse(
                timeSeries=[],
                trend="stable",
                percentChange=0.0,
                forecasts=None
            )

        # Convert currencies
        if 'currency' in df.columns:
            df = self.currency_converter.convert_dataframe(
                df, 'amount', 'currency', request.currency, 'date'
            )
            amount_col = 'converted_amount'
        else:
            amount_col = 'amount'

        # Generate time series
        time_series = self._generate_time_series(df, amount_col, "day")

        # Calculate trend
        trend, percent_change = self._calculate_trend(df, amount_col)

        return SpendingTrendResponse(
            timeSeries=time_series,
            trend=trend,
            percentChange=round(percent_change, 2),
            forecasts=None
        )

    def get_spending_comparison(
        self,
        user_id: str,
        period1_start: str,
        period1_end: str,
        period2_start: str,
        period2_end: str,
        currency: str = "USD",
        filters: Optional[Dict] = None
    ) -> SpendingComparisonResponse:
        """
        Compare spending between two periods.

        Args:
            user_id: User ID
            period1_start: Period 1 start date
            period1_end: Period 1 end date
            period2_start: Period 2 start date
            period2_end: Period 2 end date
            currency: Target currency
            filters: Optional filters

        Returns:
            SpendingComparisonResponse
        """
        # Fetch data for both periods
        df1 = self.data_fetcher.fetch_transactions(
            user_id, period1_start, period1_end, filters
        )
        df2 = self.data_fetcher.fetch_transactions(
            user_id, period2_start, period2_end, filters
        )

        # Convert currencies
        if not df1.empty and 'currency' in df1.columns:
            df1 = self.currency_converter.convert_dataframe(
                df1, 'amount', 'currency', currency, 'date'
            )
        if not df2.empty and 'currency' in df2.columns:
            df2 = self.currency_converter.convert_dataframe(
                df2, 'amount', 'currency', currency, 'date'
            )

        amount_col = 'converted_amount' if 'converted_amount' in df1.columns else 'amount'

        # Calculate metrics for each period
        period1_total = df1[amount_col].sum() if not df1.empty else 0
        period2_total = df2[amount_col].sum() if not df2.empty else 0

        period1_data = {
            'totalSpend': round(period1_total, 2),
            'transactionCount': len(df1),
            'averageTransaction': round(df1[amount_col].mean(), 2) if not df1.empty else 0,
        }

        period2_data = {
            'totalSpend': round(period2_total, 2),
            'transactionCount': len(df2),
            'averageTransaction': round(df2[amount_col].mean(), 2) if not df2.empty else 0,
        }

        # Calculate percent change
        if period1_total > 0:
            percent_change = ((period2_total - period1_total) / period1_total) * 100
        else:
            percent_change = 0.0

        difference = period2_total - period1_total

        # Determine comparison type based on date ranges
        comparison_type = self._determine_comparison_type(
            period1_start, period1_end, period2_start, period2_end
        )

        return SpendingComparisonResponse(
            comparison=PeriodComparison(
                period1=period1_data,
                period2=period2_data,
                percentChange=round(percent_change, 2),
                difference=round(difference, 2)
            ),
            comparisonType=comparison_type
        )

    def _calculate_summary(self, df: pd.DataFrame, amount_col: str) -> Summary:
        """Calculate spending summary statistics"""
        total_spend = df[amount_col].sum()
        transaction_count = len(df)
        average_transaction = df[amount_col].mean()

        # Get top category and merchant
        top_category = df.groupby('category')[amount_col].sum().idxmax() \
            if 'category' in df.columns and not df.empty else None

        top_merchant = df.groupby('merchant')[amount_col].sum().idxmax() \
            if 'merchant' in df.columns and not df.empty else None

        return Summary(
            totalSpend=round(total_spend, 2),
            transactionCount=transaction_count,
            averageTransaction=round(average_transaction, 2),
            topCategory=top_category,
            topMerchant=top_merchant
        )

    def _generate_time_series(
        self, df: pd.DataFrame, amount_col: str, group_by: str
    ) -> List[TimeSeriesData]:
        """Generate time series data grouped by specified period"""
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])

        # Determine grouping frequency
        if group_by == "day":
            freq = 'D'
        elif group_by == "week":
            freq = 'W'
        elif group_by == "month":
            freq = 'M'
        else:
            freq = 'D'

        # Group by time period
        grouped = df.set_index('date').resample(freq).agg({
            amount_col: 'sum'
        })

        time_series = []
        for date, row in grouped.iterrows():
            time_series.append(TimeSeriesData(
                date=date.strftime('%Y-%m-%d'),
                amount=round(row[amount_col], 2),
                count=len(df[df['date'].dt.date == date.date()])
            ))

        return time_series

    def _calculate_category_breakdown(
        self, df: pd.DataFrame, amount_col: str
    ) -> Dict[str, CategoryBreakdown]:
        """Calculate spending breakdown by category"""
        if 'category' not in df.columns or df.empty:
            return {}

        total_spend = df[amount_col].sum()
        category_breakdown = {}

        for category, group in df.groupby('category'):
            category_total = group[amount_col].sum()
            category_breakdown[category] = CategoryBreakdown(
                amount=round(category_total, 2),
                count=len(group),
                percent=round((category_total / total_spend * 100), 2) if total_spend > 0 else 0
            )

        return category_breakdown

    def _calculate_trend(self, df: pd.DataFrame, amount_col: str) -> tuple:
        """Calculate spending trend (increasing, decreasing, stable)"""
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')

        # Split into first half and second half
        mid_point = len(df) // 2
        first_half_total = df.iloc[:mid_point][amount_col].sum()
        second_half_total = df.iloc[mid_point:][amount_col].sum()

        if first_half_total == 0:
            percent_change = 0
            trend = "stable"
        else:
            percent_change = ((second_half_total - first_half_total) / first_half_total) * 100

            if percent_change > 10:
                trend = "increasing"
            elif percent_change < -10:
                trend = "decreasing"
            else:
                trend = "stable"

        return trend, percent_change

    def _determine_comparison_type(
        self, p1_start: str, p1_end: str, p2_start: str, p2_end: str
    ) -> str:
        """Determine type of comparison (YoY, MoM, QoQ)"""
        p1_start_date = pd.to_datetime(p1_start)
        p2_start_date = pd.to_datetime(p2_start)

        diff = (p2_start_date - p1_start_date).days

        if 350 <= diff <= 380:
            return "YoY"
        elif 25 <= diff <= 35:
            return "MoM"
        elif 85 <= diff <= 95:
            return "QoQ"
        else:
            return "Custom"

    def _empty_response(self) -> SpendingSummaryResponse:
        """Return empty response when no data is found"""
        return SpendingSummaryResponse(
            summary=Summary(
                totalSpend=0.0,
                transactionCount=0,
                averageTransaction=0.0,
                topCategory=None,
                topMerchant=None
            ),
            timeSeries=[],
            byCategory={},
            forecasts=None,
            anomalies=None
        )
