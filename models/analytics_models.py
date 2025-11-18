from pydantic import BaseModel, Field
from typing import Optional, Dict, List, Any
from datetime import datetime
from enum import Enum


class GroupByType(str, Enum):
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    CATEGORY = "category"
    MERCHANT = "merchant"


class ReportType(str, Enum):
    SUMMARY = "summary"
    DETAILED = "detailed"
    COMPARATIVE = "comparative"
    FORECAST = "forecast"


class OutputFormat(str, Enum):
    JSON = "json"
    CSV = "csv"
    EXCEL = "excel"
    PDF = "pdf"


class ScheduleFrequency(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"


class Filters(BaseModel):
    categories: Optional[List[str]] = None
    merchants: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    minAmount: Optional[float] = None
    maxAmount: Optional[float] = None


class AnalyticsRequest(BaseModel):
    userId: str
    startDate: str
    endDate: str
    currency: str = "USD"
    filters: Optional[Filters] = None
    groupBy: Optional[GroupByType] = None
    includeForecasts: bool = False


class TimeSeriesData(BaseModel):
    date: str
    amount: float
    count: int


class CategoryBreakdown(BaseModel):
    amount: float
    count: int
    percent: float


class Summary(BaseModel):
    totalSpend: float
    transactionCount: int
    averageTransaction: float
    topCategory: Optional[str] = None
    topMerchant: Optional[str] = None


class Anomaly(BaseModel):
    date: str
    merchant: str
    amount: float
    reason: str


class Forecasts(BaseModel):
    nextMonth: Optional[float] = None
    nextQuarter: Optional[float] = None
    confidence: float


class SpendingSummaryResponse(BaseModel):
    summary: Summary
    timeSeries: List[TimeSeriesData]
    byCategory: Dict[str, CategoryBreakdown]
    forecasts: Optional[Forecasts] = None
    anomalies: Optional[List[Anomaly]] = None


class SpendingByCategoryResponse(BaseModel):
    categories: Dict[str, CategoryBreakdown]
    totalSpend: float
    topCategory: str


class MerchantData(BaseModel):
    totalSpend: float
    transactionCount: int
    averageTransaction: float
    firstPurchase: str
    lastPurchase: str


class SpendingByMerchantResponse(BaseModel):
    merchants: Dict[str, MerchantData]
    totalSpend: float
    topMerchant: str


class SpendingTrendResponse(BaseModel):
    timeSeries: List[TimeSeriesData]
    trend: str  # "increasing", "decreasing", "stable"
    percentChange: float
    forecasts: Optional[Forecasts] = None


class PeriodComparison(BaseModel):
    period1: Dict[str, Any]
    period2: Dict[str, Any]
    percentChange: float
    difference: float


class SpendingComparisonResponse(BaseModel):
    comparison: PeriodComparison
    comparisonType: str  # "YoY", "MoM", "QoQ"


class BudgetRecommendation(BaseModel):
    category: str
    recommendedBudget: float
    currentAverage: float
    confidence: float


class PredictiveAnalyticsResponse(BaseModel):
    forecasts: Forecasts
    budgetRecommendations: List[BudgetRecommendation]
    anomalies: List[Anomaly]
    emergingCategories: List[str]


class TaxDeduction(BaseModel):
    category: str
    amount: float
    taxCategory: str
    deductiblePercent: float
    potentialDeduction: float


class TaxIntelligenceResponse(BaseModel):
    totalDeductible: float
    deductions: List[TaxDeduction]
    missingReceipts: List[Dict[str, Any]]
    quarterlyBreakdown: Dict[str, float]
    jurisdiction: str


class MerchantTrend(BaseModel):
    merchant: str
    trend: str  # "growing", "declining", "stable"
    percentChange: float


class MerchantInsightsResponse(BaseModel):
    topMerchants: Dict[str, MerchantData]
    merchantTrends: List[MerchantTrend]
    categoryDistribution: Dict[str, float]
    loyaltyOpportunities: List[str]


class ReportRequest(BaseModel):
    userId: str
    reportType: ReportType
    startDate: str
    endDate: str
    filters: Optional[Filters] = None
    outputFormat: OutputFormat = OutputFormat.JSON
    includeCharts: bool = True
    scheduleFrequency: Optional[ScheduleFrequency] = None
    emailRecipients: Optional[List[str]] = None


class ReportResponse(BaseModel):
    reportId: str
    reportType: str
    generatedAt: str
    data: Dict[str, Any]
    downloadUrl: Optional[str] = None
    scheduled: bool = False
