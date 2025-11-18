from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional, List
import os
from dotenv import load_dotenv

from models.analytics_models import (
    AnalyticsRequest,
    SpendingSummaryResponse,
    SpendingByCategoryResponse,
    SpendingByMerchantResponse,
    SpendingTrendResponse,
    SpendingComparisonResponse,
    PredictiveAnalyticsResponse,
    TaxIntelligenceResponse,
    MerchantInsightsResponse,
    ReportRequest,
    ReportResponse,
)
from services.spending_analytics import SpendingAnalyticsService
from services.predictive import PredictiveAnalyticsService
from services.tax_intelligence import TaxIntelligenceService
from services.merchant_insights import MerchantInsightsService
from services.report_builder import ReportBuilderService

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Citrus Analytics Engine",
    description="Advanced analytics engine providing enterprise-grade business intelligence, predictive analytics, and automated reporting for the Citrus platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
DATA_SOURCE = os.getenv("DATA_SOURCE", "mock")
TAX_JURISDICTION = os.getenv("TAX_JURISDICTION", "US")

spending_service = SpendingAnalyticsService(data_source=DATA_SOURCE)
predictive_service = PredictiveAnalyticsService(data_source=DATA_SOURCE)
tax_service = TaxIntelligenceService(data_source=DATA_SOURCE, jurisdiction=TAX_JURISDICTION)
merchant_service = MerchantInsightsService(data_source=DATA_SOURCE)
report_service = ReportBuilderService(data_source=DATA_SOURCE)


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Citrus Analytics Engine",
        "version": "1.0.0",
        "status": "operational",
        "documentation": "/docs",
        "endpoints": {
            "spending": "/api/analytics/spending-*",
            "predictive": "/api/analytics/predictive",
            "tax": "/api/analytics/tax-intelligence",
            "merchant": "/api/analytics/merchant-insights",
            "reports": "/api/reports/*"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "spending_analytics": "operational",
            "predictive_analytics": "operational",
            "tax_intelligence": "operational",
            "merchant_insights": "operational",
            "report_builder": "operational"
        }
    }


# Spending Analytics Endpoints

@app.post("/api/analytics/spending-summary", response_model=SpendingSummaryResponse)
async def get_spending_summary(request: AnalyticsRequest):
    """
    Get comprehensive spending summary with time series and category breakdown.

    - **userId**: User identifier
    - **startDate**: Start date (ISO format: YYYY-MM-DD)
    - **endDate**: End date (ISO format: YYYY-MM-DD)
    - **currency**: Target currency (default: USD)
    - **filters**: Optional filters (categories, merchants, tags, amounts)
    - **groupBy**: Grouping period (day, week, month, category, merchant)
    - **includeForecasts**: Include predictive forecasts
    """
    try:
        result = spending_service.get_spending_summary(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@app.post("/api/analytics/spending-by-category", response_model=SpendingByCategoryResponse)
async def get_spending_by_category(request: AnalyticsRequest):
    """
    Get spending breakdown by category.

    Returns detailed breakdown of spending across all categories with percentages.
    """
    try:
        result = spending_service.get_spending_by_category(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@app.post("/api/analytics/spending-by-merchant", response_model=SpendingByMerchantResponse)
async def get_spending_by_merchant(request: AnalyticsRequest):
    """
    Get spending breakdown by merchant.

    Returns top merchants with transaction counts, totals, and averages.
    """
    try:
        result = spending_service.get_spending_by_merchant(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@app.post("/api/analytics/spending-trend", response_model=SpendingTrendResponse)
async def get_spending_trend(request: AnalyticsRequest):
    """
    Get spending trend analysis.

    Returns time series data with trend direction (increasing, decreasing, stable)
    and percent change.
    """
    try:
        result = spending_service.get_spending_trend(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@app.post("/api/analytics/spending-comparison", response_model=SpendingComparisonResponse)
async def get_spending_comparison(
    user_id: str = Query(..., description="User identifier"),
    period1_start: str = Query(..., description="Period 1 start date"),
    period1_end: str = Query(..., description="Period 1 end date"),
    period2_start: str = Query(..., description="Period 2 start date"),
    period2_end: str = Query(..., description="Period 2 end date"),
    currency: str = Query("USD", description="Target currency")
):
    """
    Compare spending between two time periods.

    Supports Year-over-Year (YoY), Month-over-Month (MoM),
    and Quarter-over-Quarter (QoQ) comparisons.
    """
    try:
        result = spending_service.get_spending_comparison(
            user_id=user_id,
            period1_start=period1_start,
            period1_end=period1_end,
            period2_start=period2_start,
            period2_end=period2_end,
            currency=currency
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


# Predictive Analytics Endpoints

@app.post("/api/analytics/predictive", response_model=PredictiveAnalyticsResponse)
async def get_predictive_analytics(request: AnalyticsRequest):
    """
    Get predictive analytics including forecasts, anomalies, and budget recommendations.

    - **Forecasts**: Predict next month/quarter spending
    - **Anomalies**: Detect unusual transactions
    - **Budget Recommendations**: Suggest budgets by category
    - **Emerging Categories**: Identify growing spending areas
    """
    try:
        result = predictive_service.get_predictive_analytics(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


# Tax Intelligence Endpoints

@app.post("/api/analytics/tax-intelligence", response_model=TaxIntelligenceResponse)
async def get_tax_intelligence(request: AnalyticsRequest):
    """
    Get tax intelligence analysis.

    - **Deductions**: Identify potential tax deductions
    - **Category Mapping**: Map expenses to tax form categories
    - **Missing Receipts**: Flag transactions requiring documentation
    - **Quarterly Reports**: Breakdown by fiscal quarter
    - **Multi-Jurisdiction**: Support for US, CA, UK, EU tax codes
    """
    try:
        result = tax_service.get_tax_intelligence(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


# Merchant Insights Endpoints

@app.post("/api/analytics/merchant-insights", response_model=MerchantInsightsResponse)
async def get_merchant_insights(request: AnalyticsRequest):
    """
    Get merchant insights and analysis.

    - **Top Merchants**: Ranked by spend, frequency, average
    - **Merchant Trends**: Growing/declining relationships
    - **Category Distribution**: Spending distribution across categories
    - **Loyalty Opportunities**: Identify reward program opportunities
    """
    try:
        result = merchant_service.get_merchant_insights(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


# Report Builder Endpoints

@app.post("/api/reports/build", response_model=ReportResponse)
async def build_report(request: ReportRequest):
    """
    Build a custom report.

    - **Report Types**: Summary, Detailed, Comparative, Forecast
    - **Output Formats**: JSON, CSV, Excel, PDF
    - **Visualizations**: Bar, line, pie, heatmap charts
    - **Scheduled Reports**: Daily, weekly, monthly, quarterly
    - **Email Delivery**: Send reports via email
    """
    try:
        result = report_service.build_report(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@app.post("/api/reports/schedule")
async def schedule_report(request: ReportRequest):
    """
    Schedule a recurring report.

    Configure automated report generation and delivery on a schedule.
    """
    try:
        result = report_service.schedule_report(
            request=request,
            email_recipients=request.emailRecipients
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


# Analytics Dashboard Endpoint (Combined)

@app.post("/api/analytics/dashboard")
async def get_analytics_dashboard(request: AnalyticsRequest):
    """
    Get a comprehensive analytics dashboard with all key metrics.

    Combines spending analytics, predictive insights, tax intelligence,
    and merchant insights into a single response.
    """
    try:
        # Gather data from all services
        spending_summary = spending_service.get_spending_summary(request)
        predictive = predictive_service.get_predictive_analytics(request)
        tax = tax_service.get_tax_intelligence(request)
        merchant = merchant_service.get_merchant_insights(request)

        return {
            "spending": spending_summary,
            "predictive": predictive,
            "tax": tax,
            "merchant": merchant,
            "generatedAt": spending_summary.summary.dict()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


# Error handlers

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 handler"""
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not Found",
            "message": "The requested endpoint does not exist",
            "documentation": "/docs"
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Custom 500 handler"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "details": str(exc)
        }
    )


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")

    print(f"""
    🍊 Citrus Analytics Engine Starting...

    📊 Endpoints:
    - Spending Analytics: /api/analytics/spending-*
    - Predictive Analytics: /api/analytics/predictive
    - Tax Intelligence: /api/analytics/tax-intelligence
    - Merchant Insights: /api/analytics/merchant-insights
    - Report Builder: /api/reports/*

    📚 Documentation: http://{host}:{port}/docs
    🔍 Health Check: http://{host}:{port}/health
    """)

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
