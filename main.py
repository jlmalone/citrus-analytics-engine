"""Main FastAPI application for Citrus Analytics Engine."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import Dict, Any

from models.analytics_models import AnalyticsRequest, AnalyticsResponse
from services.spending_analytics import SpendingAnalytics
from utils.data_fetcher import DataFetcher
from utils.currency_converter import CurrencyConverter

# Initialize FastAPI app
app = FastAPI(
    title="Citrus Analytics Engine",
    description="Enterprise-grade business intelligence and analytics for the Citrus platform",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
data_fetcher = DataFetcher(data_source="mock")
spending_analytics = SpendingAnalytics(data_fetcher)
currency_converter = CurrencyConverter()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "Citrus Analytics Engine",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/api/analytics/spending-summary", response_model=AnalyticsResponse)
async def spending_summary(request: AnalyticsRequest) -> AnalyticsResponse:
    """
    Get comprehensive spending summary with analytics.

    Args:
        request: Analytics request parameters

    Returns:
        Analytics response with summary, time series, and breakdowns
    """
    try:
        return spending_analytics.analyze(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analytics/spending-by-category")
async def spending_by_category(request: AnalyticsRequest) -> Dict[str, Any]:
    """
    Get spending breakdown by category.

    Args:
        request: Analytics request parameters

    Returns:
        Category breakdown data
    """
    try:
        result = spending_analytics.analyze(request)
        return {
            "byCategory": result.by_category,
            "summary": {
                "totalSpend": result.summary.total_spend,
                "topCategory": result.summary.top_category
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analytics/spending-by-merchant")
async def spending_by_merchant(request: AnalyticsRequest) -> Dict[str, Any]:
    """
    Get spending breakdown by merchant.

    Args:
        request: Analytics request parameters

    Returns:
        Merchant breakdown data
    """
    try:
        merchants = spending_analytics.get_spending_by_merchant(
            request.user_id,
            request.start_date,
            request.end_date
        )
        # Sort by amount descending
        sorted_merchants = dict(sorted(merchants.items(), key=lambda x: x[1], reverse=True))
        return {
            "merchants": sorted_merchants,
            "topMerchant": list(sorted_merchants.keys())[0] if sorted_merchants else None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analytics/spending-trend")
async def spending_trend(request: AnalyticsRequest) -> Dict[str, Any]:
    """
    Get spending trend over time.

    Args:
        request: Analytics request parameters

    Returns:
        Time series trend data
    """
    try:
        result = spending_analytics.analyze(request)
        return {
            "timeSeries": result.time_series,
            "summary": {
                "totalSpend": result.summary.total_spend,
                "transactionCount": result.summary.transaction_count
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analytics/spending-comparison")
async def spending_comparison(
    user_id: str,
    period1_start: datetime,
    period1_end: datetime,
    period2_start: datetime,
    period2_end: datetime
) -> Dict[str, Any]:
    """
    Compare spending between two periods.

    Args:
        user_id: User identifier
        period1_start: Period 1 start date
        period1_end: Period 1 end date
        period2_start: Period 2 start date
        period2_end: Period 2 end date

    Returns:
        Period comparison data
    """
    try:
        return spending_analytics.compare_periods(
            user_id,
            period1_start,
            period1_end,
            period2_start,
            period2_end
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/currency/rates")
async def get_currency_rates() -> Dict[str, Any]:
    """
    Get supported currencies and exchange rates.

    Returns:
        Currency information
    """
    try:
        currencies = currency_converter.get_supported_currencies()
        return {
            "baseCurrency": "USD",
            "supportedCurrencies": currencies,
            "rates": {
                curr: currency_converter.get_rate("USD", curr)
                for curr in currencies
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/currency/convert")
async def convert_currency(
    amount: float,
    from_currency: str,
    to_currency: str
) -> Dict[str, Any]:
    """
    Convert amount between currencies.

    Args:
        amount: Amount to convert
        from_currency: Source currency code
        to_currency: Target currency code

    Returns:
        Conversion result
    """
    try:
        converted = currency_converter.convert(amount, from_currency, to_currency)
        rate = currency_converter.get_rate(from_currency, to_currency)
        return {
            "amount": amount,
            "fromCurrency": from_currency,
            "toCurrency": to_currency,
            "convertedAmount": converted,
            "exchangeRate": rate
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
