"""Pydantic models for analytics requests and responses."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


class GroupBy(str, Enum):
    """Grouping options for analytics."""
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    CATEGORY = "category"
    MERCHANT = "merchant"


class AnalyticsFilters(BaseModel):
    """Filters for analytics queries."""
    categories: Optional[List[str]] = None
    merchants: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None


class AnalyticsRequest(BaseModel):
    """Request model for analytics queries."""
    model_config = ConfigDict(populate_by_name=True)

    user_id: str = Field(..., alias="userId")
    start_date: datetime = Field(..., alias="startDate")
    end_date: datetime = Field(..., alias="endDate")
    currency: str = "USD"
    filters: Optional[AnalyticsFilters] = None
    group_by: Optional[GroupBy] = Field(None, alias="groupBy")
    include_forecasts: bool = Field(False, alias="includeForecasts")


class CategoryBreakdown(BaseModel):
    """Breakdown by category."""
    amount: float
    count: int
    percent: float


class TimeSeriesPoint(BaseModel):
    """Single point in time series."""
    date: str
    amount: float
    count: int


class ForecastData(BaseModel):
    """Forecast data."""
    next_month: float = Field(..., alias="nextMonth")
    confidence: float


class Anomaly(BaseModel):
    """Detected anomaly."""
    date: str
    merchant: str
    amount: float
    reason: str


class AnalyticsSummary(BaseModel):
    """Summary statistics."""
    model_config = ConfigDict(populate_by_name=True)

    total_spend: float = Field(..., alias="totalSpend")
    transaction_count: int = Field(..., alias="transactionCount")
    average_transaction: float = Field(..., alias="averageTransaction")
    top_category: Optional[str] = Field(None, alias="topCategory")
    top_merchant: Optional[str] = Field(None, alias="topMerchant")


class AnalyticsResponse(BaseModel):
    """Response model for analytics queries."""
    model_config = ConfigDict(populate_by_name=True)

    summary: AnalyticsSummary
    time_series: List[TimeSeriesPoint] = Field(default_factory=list, alias="timeSeries")
    by_category: Dict[str, CategoryBreakdown] = Field(default_factory=dict, alias="byCategory")
    forecasts: Optional[ForecastData] = None
    anomalies: List[Anomaly] = Field(default_factory=list)


class Receipt(BaseModel):
    """Receipt data model."""
    id: str
    user_id: str
    merchant: str
    amount: float
    currency: str = "USD"
    category: str
    date: datetime
    tags: List[str] = Field(default_factory=list)
    description: Optional[str] = None
