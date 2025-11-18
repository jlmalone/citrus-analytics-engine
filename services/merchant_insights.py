from typing import List, Dict, Any
import pandas as pd
from datetime import datetime
from utils.data_fetcher import DataFetcher
from utils.currency_converter import CurrencyConverter
from models.analytics_models import (
    AnalyticsRequest,
    MerchantInsightsResponse,
    MerchantData,
    MerchantTrend,
)


class MerchantInsightsService:
    """
    Provides merchant insights including top merchants, trends,
    and loyalty opportunities.
    """

    # Common loyalty programs by merchant
    LOYALTY_PROGRAMS = {
        "Starbucks": "Starbucks Rewards",
        "Amazon": "Amazon Prime",
        "Target": "Target Circle",
        "Whole Foods": "Amazon Prime (Whole Foods benefits)",
        "Chipotle": "Chipotle Rewards",
        "McDonald's": "MyMcDonald's Rewards",
        "Dunkin": "DD Perks",
        "Walgreens": "myWalgreens",
        "CVS": "CVS ExtraCare",
        "Walmart": "Walmart+",
        "Kroger": "Kroger Plus",
        "Safeway": "Safeway for U",
        "Best Buy": "Best Buy Totaltech",
        "Home Depot": "Home Depot Pro Xtra",
        "Lowe's": "Lowe's Rewards",
    }

    def __init__(self, data_source: str = "mock"):
        """
        Initialize MerchantInsightsService.

        Args:
            data_source: Data source type
        """
        self.data_fetcher = DataFetcher(data_source)
        self.currency_converter = CurrencyConverter()

    def get_merchant_insights(
        self, request: AnalyticsRequest
    ) -> MerchantInsightsResponse:
        """
        Get comprehensive merchant insights.

        Args:
            request: Analytics request

        Returns:
            MerchantInsightsResponse with merchant analytics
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

        # Convert currencies
        if 'currency' in df.columns:
            df = self.currency_converter.convert_dataframe(
                df, 'amount', 'currency', request.currency, 'date'
            )
            amount_col = 'converted_amount'
        else:
            amount_col = 'amount'

        # Get top merchants
        top_merchants = self._get_top_merchants(df, amount_col, top_n=10)

        # Analyze merchant trends
        merchant_trends = self._analyze_merchant_trends(df, amount_col)

        # Calculate category distribution
        category_distribution = self._calculate_category_distribution(df, amount_col)

        # Identify loyalty opportunities
        loyalty_opportunities = self._identify_loyalty_opportunities(
            df, amount_col, top_merchants
        )

        return MerchantInsightsResponse(
            topMerchants=top_merchants,
            merchantTrends=merchant_trends,
            categoryDistribution=category_distribution,
            loyaltyOpportunities=loyalty_opportunities
        )

    def _get_top_merchants(
        self, df: pd.DataFrame, amount_col: str, top_n: int = 10
    ) -> Dict[str, MerchantData]:
        """
        Get top merchants by total spend.
        """
        if 'merchant' not in df.columns or df.empty:
            return {}

        top_merchants = {}

        # Group by merchant and calculate stats
        merchant_groups = df.groupby('merchant')

        merchant_stats = []
        for merchant, group in merchant_groups:
            total_spend = group[amount_col].sum()
            merchant_stats.append({
                'merchant': merchant,
                'totalSpend': total_spend,
                'transactionCount': len(group),
                'averageTransaction': group[amount_col].mean(),
                'firstPurchase': group['date'].min(),
                'lastPurchase': group['date'].max(),
            })

        # Sort by total spend and take top N
        merchant_stats.sort(key=lambda x: x['totalSpend'], reverse=True)
        top_stats = merchant_stats[:top_n]

        # Convert to MerchantData format
        for stat in top_stats:
            top_merchants[stat['merchant']] = MerchantData(
                totalSpend=round(stat['totalSpend'], 2),
                transactionCount=stat['transactionCount'],
                averageTransaction=round(stat['averageTransaction'], 2),
                firstPurchase=str(stat['firstPurchase']),
                lastPurchase=str(stat['lastPurchase'])
            )

        return top_merchants

    def _analyze_merchant_trends(
        self, df: pd.DataFrame, amount_col: str
    ) -> List[MerchantTrend]:
        """
        Analyze spending trends for each merchant.
        """
        if 'merchant' not in df.columns or df.empty:
            return []

        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])

        # Split data into first half and second half
        mid_date = df['date'].min() + (df['date'].max() - df['date'].min()) / 2

        first_half = df[df['date'] <= mid_date]
        second_half = df[df['date'] > mid_date]

        trends = []

        for merchant in df['merchant'].unique():
            first_half_spending = first_half[first_half['merchant'] == merchant][amount_col].sum()
            second_half_spending = second_half[second_half['merchant'] == merchant][amount_col].sum()

            # Calculate trend
            if first_half_spending > 0:
                percent_change = ((second_half_spending - first_half_spending) / first_half_spending) * 100

                if percent_change > 20:
                    trend = "growing"
                elif percent_change < -20:
                    trend = "declining"
                else:
                    trend = "stable"

            elif second_half_spending > 0:
                trend = "growing"
                percent_change = 100.0
            else:
                continue

            trends.append(MerchantTrend(
                merchant=merchant,
                trend=trend,
                percentChange=round(percent_change, 2)
            ))

        # Sort by absolute percent change
        trends.sort(key=lambda x: abs(x.percentChange), reverse=True)

        return trends[:15]  # Return top 15 trends

    def _calculate_category_distribution(
        self, df: pd.DataFrame, amount_col: str
    ) -> Dict[str, float]:
        """
        Calculate spending distribution across categories.
        """
        if 'category' not in df.columns or df.empty:
            return {}

        total_spend = df[amount_col].sum()

        if total_spend == 0:
            return {}

        category_spending = df.groupby('category')[amount_col].sum()

        distribution = {}
        for category, amount in category_spending.items():
            percentage = (amount / total_spend) * 100
            distribution[category] = round(percentage, 2)

        # Sort by percentage
        distribution = dict(sorted(
            distribution.items(),
            key=lambda x: x[1],
            reverse=True
        ))

        return distribution

    def _identify_loyalty_opportunities(
        self,
        df: pd.DataFrame,
        amount_col: str,
        top_merchants: Dict[str, MerchantData]
    ) -> List[str]:
        """
        Identify loyalty program opportunities based on spending patterns.
        """
        opportunities = []

        for merchant, data in top_merchants.items():
            # Check if merchant has a known loyalty program
            if merchant in self.LOYALTY_PROGRAMS:
                # Recommend if significant spending
                if data.totalSpend > 100 or data.transactionCount >= 3:
                    program_name = self.LOYALTY_PROGRAMS[merchant]
                    opportunities.append(
                        f"{merchant} - {program_name} (${data.totalSpend:.2f} total spend)"
                    )

        # Check for high-frequency merchants without known programs
        for merchant, data in top_merchants.items():
            if merchant not in self.LOYALTY_PROGRAMS:
                if data.transactionCount >= 5:
                    opportunities.append(
                        f"{merchant} - Check for loyalty program ({data.transactionCount} visits)"
                    )

        return opportunities[:10]  # Return top 10 opportunities

    def get_merchant_comparison(
        self,
        user_id: str,
        start_date: str,
        end_date: str,
        merchants: List[str],
        currency: str = "USD"
    ) -> Dict[str, Any]:
        """
        Compare spending across specific merchants.

        Args:
            user_id: User ID
            start_date: Start date
            end_date: End date
            merchants: List of merchant names to compare
            currency: Target currency

        Returns:
            Comparison data for specified merchants
        """
        df = self.data_fetcher.fetch_transactions(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )

        if df.empty:
            return {}

        # Filter for specified merchants
        df = df[df['merchant'].isin(merchants)]

        if df.empty:
            return {}

        # Convert currencies
        if 'currency' in df.columns:
            df = self.currency_converter.convert_dataframe(
                df, 'amount', 'currency', currency, 'date'
            )
            amount_col = 'converted_amount'
        else:
            amount_col = 'amount'

        comparison = {}

        for merchant in merchants:
            merchant_df = df[df['merchant'] == merchant]

            if not merchant_df.empty:
                comparison[merchant] = {
                    'totalSpend': round(merchant_df[amount_col].sum(), 2),
                    'transactionCount': len(merchant_df),
                    'averageTransaction': round(merchant_df[amount_col].mean(), 2),
                    'categories': merchant_df['category'].value_counts().to_dict()
                        if 'category' in merchant_df.columns else {}
                }

        return comparison

    def get_merchant_timeline(
        self,
        user_id: str,
        merchant: str,
        start_date: str,
        end_date: str,
        currency: str = "USD"
    ) -> List[Dict[str, Any]]:
        """
        Get spending timeline for a specific merchant.

        Args:
            user_id: User ID
            merchant: Merchant name
            start_date: Start date
            end_date: End date
            currency: Target currency

        Returns:
            Timeline of transactions with the merchant
        """
        df = self.data_fetcher.fetch_transactions(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )

        if df.empty:
            return []

        # Filter for specific merchant
        df = df[df['merchant'] == merchant]

        if df.empty:
            return []

        # Convert currencies
        if 'currency' in df.columns:
            df = self.currency_converter.convert_dataframe(
                df, 'amount', 'currency', currency, 'date'
            )
            amount_col = 'converted_amount'
        else:
            amount_col = 'amount'

        # Sort by date
        df = df.sort_values('date')

        # Create timeline
        timeline = []
        for _, row in df.iterrows():
            timeline.append({
                'date': str(row['date']),
                'amount': round(row[amount_col], 2),
                'category': row.get('category', 'Unknown'),
                'description': row.get('description', '')
            })

        return timeline

    def _empty_response(self) -> MerchantInsightsResponse:
        """Return empty response when no data is available"""
        return MerchantInsightsResponse(
            topMerchants={},
            merchantTrends=[],
            categoryDistribution={},
            loyaltyOpportunities=[]
        )
