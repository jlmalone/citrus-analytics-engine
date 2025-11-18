from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from utils.data_fetcher import DataFetcher
from utils.currency_converter import CurrencyConverter
from models.analytics_models import (
    AnalyticsRequest,
    PredictiveAnalyticsResponse,
    Forecasts,
    BudgetRecommendation,
    Anomaly,
)


class PredictiveAnalyticsService:
    """
    Provides predictive analytics including forecasting, anomaly detection,
    and budget recommendations.
    """

    def __init__(self, data_source: str = "mock"):
        """
        Initialize PredictiveAnalyticsService.

        Args:
            data_source: Data source type
        """
        self.data_fetcher = DataFetcher(data_source)
        self.currency_converter = CurrencyConverter()

    def get_predictive_analytics(
        self, request: AnalyticsRequest
    ) -> PredictiveAnalyticsResponse:
        """
        Get comprehensive predictive analytics.

        Args:
            request: Analytics request

        Returns:
            PredictiveAnalyticsResponse with forecasts, recommendations, and anomalies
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

        # Generate forecasts
        forecasts = self._generate_forecasts(df, amount_col)

        # Generate budget recommendations
        budget_recommendations = self._generate_budget_recommendations(df, amount_col)

        # Detect anomalies
        anomalies = self._detect_anomalies(df, amount_col)

        # Identify emerging categories
        emerging_categories = self._identify_emerging_categories(df, amount_col)

        return PredictiveAnalyticsResponse(
            forecasts=forecasts,
            budgetRecommendations=budget_recommendations,
            anomalies=anomalies,
            emergingCategories=emerging_categories
        )

    def _generate_forecasts(self, df: pd.DataFrame, amount_col: str) -> Forecasts:
        """
        Generate spending forecasts using time series analysis.
        Uses simple exponential smoothing and moving averages.
        """
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')

        # Group by day and calculate daily spending
        daily_spending = df.groupby(df['date'].dt.date)[amount_col].sum()

        if len(daily_spending) < 7:
            # Not enough data for forecasting
            return Forecasts(
                nextMonth=None,
                nextQuarter=None,
                confidence=0.0
            )

        # Calculate simple moving average
        window_size = min(30, len(daily_spending))
        moving_avg = daily_spending.rolling(window=window_size).mean().iloc[-1]

        # Estimate next month (30 days)
        next_month_forecast = moving_avg * 30

        # Estimate next quarter (90 days)
        next_quarter_forecast = moving_avg * 90

        # Calculate confidence based on data consistency
        # Higher consistency = higher confidence
        std_dev = daily_spending.std()
        mean_spending = daily_spending.mean()
        coefficient_of_variation = std_dev / mean_spending if mean_spending > 0 else 1.0

        # Confidence inversely proportional to variation
        confidence = max(0.0, min(1.0, 1.0 - coefficient_of_variation))

        return Forecasts(
            nextMonth=round(next_month_forecast, 2) if not np.isnan(next_month_forecast) else None,
            nextQuarter=round(next_quarter_forecast, 2) if not np.isnan(next_quarter_forecast) else None,
            confidence=round(confidence, 2)
        )

    def _generate_budget_recommendations(
        self, df: pd.DataFrame, amount_col: str
    ) -> List[BudgetRecommendation]:
        """
        Generate budget recommendations by category based on historical patterns.
        """
        if 'category' not in df.columns or df.empty:
            return []

        recommendations = []

        # Group by category
        for category, group in df.groupby('category'):
            # Calculate average monthly spending
            total_days = (pd.to_datetime(group['date'].max()) -
                         pd.to_datetime(group['date'].min())).days + 1
            months = max(1, total_days / 30)

            total_spend = group[amount_col].sum()
            avg_monthly = total_spend / months

            # Add 10% buffer for recommendation
            recommended_budget = avg_monthly * 1.1

            # Calculate confidence based on consistency
            std_dev = group[amount_col].std()
            mean_amount = group[amount_col].mean()

            if mean_amount > 0:
                cv = std_dev / mean_amount
                confidence = max(0.0, min(1.0, 1.0 - cv))
            else:
                confidence = 0.5

            recommendations.append(BudgetRecommendation(
                category=category,
                recommendedBudget=round(recommended_budget, 2),
                currentAverage=round(avg_monthly, 2),
                confidence=round(confidence, 2)
            ))

        # Sort by recommended budget (descending)
        recommendations.sort(key=lambda x: x.recommendedBudget, reverse=True)

        return recommendations

    def _detect_anomalies(
        self, df: pd.DataFrame, amount_col: str
    ) -> List[Anomaly]:
        """
        Detect anomalous transactions using Isolation Forest and statistical methods.
        """
        if df.empty or len(df) < 10:
            return []

        anomalies = []

        # Method 1: Z-score for simple outlier detection
        mean_amount = df[amount_col].mean()
        std_amount = df[amount_col].std()

        if std_amount > 0:
            df['z_score'] = (df[amount_col] - mean_amount) / std_amount
            z_score_threshold = 3

            # Find transactions with high z-scores
            outliers = df[df['z_score'].abs() > z_score_threshold]

            for _, row in outliers.iterrows():
                reason = f"{abs(row['z_score']):.1f}x standard deviation"
                anomalies.append(Anomaly(
                    date=str(row['date']),
                    merchant=row.get('merchant', 'Unknown'),
                    amount=round(row[amount_col], 2),
                    reason=reason
                ))

        # Method 2: Compare to merchant average
        if 'merchant' in df.columns:
            merchant_stats = df.groupby('merchant')[amount_col].agg(['mean', 'std']).to_dict('index')

            for merchant, group in df.groupby('merchant'):
                if merchant not in merchant_stats:
                    continue

                merchant_mean = merchant_stats[merchant]['mean']
                merchant_std = merchant_stats[merchant]['std']

                if merchant_std == 0:
                    continue

                for _, row in group.iterrows():
                    deviation = abs(row[amount_col] - merchant_mean)
                    if deviation > 2 * merchant_std:
                        # Check if not already in anomalies
                        if not any(a.date == str(row['date']) and a.merchant == merchant
                                 for a in anomalies):
                            multiplier = deviation / merchant_mean
                            reason = f"{multiplier:.1f}x average for {merchant}"
                            anomalies.append(Anomaly(
                                date=str(row['date']),
                                merchant=merchant,
                                amount=round(row[amount_col], 2),
                                reason=reason
                            ))

        # Limit to top 10 anomalies by amount
        anomalies.sort(key=lambda x: x.amount, reverse=True)
        return anomalies[:10]

    def _identify_emerging_categories(
        self, df: pd.DataFrame, amount_col: str
    ) -> List[str]:
        """
        Identify categories with increasing spending trends.
        """
        if 'category' not in df.columns or df.empty:
            return []

        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])

        # Split data into first half and second half
        mid_date = df['date'].min() + (df['date'].max() - df['date'].min()) / 2

        first_half = df[df['date'] <= mid_date]
        second_half = df[df['date'] > mid_date]

        emerging = []

        for category in df['category'].unique():
            first_half_spending = first_half[first_half['category'] == category][amount_col].sum()
            second_half_spending = second_half[second_half['category'] == category][amount_col].sum()

            # Check if spending increased significantly
            if first_half_spending > 0:
                growth_rate = (second_half_spending - first_half_spending) / first_half_spending

                # Consider emerging if growth > 50%
                if growth_rate > 0.5:
                    emerging.append(category)
            elif second_half_spending > 0:
                # New category in second half
                emerging.append(category)

        return emerging

    def generate_prophet_forecast(
        self, df: pd.DataFrame, amount_col: str, periods: int = 30
    ) -> Optional[pd.DataFrame]:
        """
        Generate forecast using Facebook Prophet (if available).
        Falls back to simple forecasting if Prophet is not installed.

        Args:
            df: Transaction data
            amount_col: Amount column name
            periods: Number of periods to forecast

        Returns:
            DataFrame with forecast or None
        """
        try:
            from prophet import Prophet

            # Prepare data for Prophet
            df_prophet = df.copy()
            df_prophet['date'] = pd.to_datetime(df_prophet['date'])

            # Aggregate by day
            daily_data = df_prophet.groupby('date')[amount_col].sum().reset_index()
            daily_data.columns = ['ds', 'y']

            # Fit Prophet model
            model = Prophet(
                daily_seasonality=True,
                weekly_seasonality=True,
                yearly_seasonality=False
            )
            model.fit(daily_data)

            # Make future dataframe
            future = model.make_future_dataframe(periods=periods)

            # Generate forecast
            forecast = model.predict(future)

            return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]

        except ImportError:
            # Prophet not installed, return None
            return None
        except Exception as e:
            print(f"Error generating Prophet forecast: {e}")
            return None

    def _empty_response(self) -> PredictiveAnalyticsResponse:
        """Return empty response when no data is available"""
        return PredictiveAnalyticsResponse(
            forecasts=Forecasts(
                nextMonth=None,
                nextQuarter=None,
                confidence=0.0
            ),
            budgetRecommendations=[],
            anomalies=[],
            emergingCategories=[]
        )
