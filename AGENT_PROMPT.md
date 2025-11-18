# 🤖 CLAUDE CODE WEB AGENT TASK - Citrus Analytics Engine

**Repository**: citrus-analytics-engine
**Priority**: 🔴 CRITICAL
**Estimated Effort**: 10-14 hours

## ⚠️ IDEMPOTENCY CHECK
```bash
if [ -f ".claude-agent-completed" ]; then
    echo "✅ Task already completed!"
    cat .claude-agent-completed
    exit 0
fi
```

## 📋 TASK: Build Advanced Analytics Engine

### Overview
Build a **Python/FastAPI analytics engine** that provides enterprise-grade business intelligence, predictive analytics, and automated reporting for the Citrus platform.

### Tech Stack
- Python 3.11+, FastAPI
- Pandas, NumPy, scikit-learn
- Plotly/Matplotlib for charts
- PostgreSQL or Firebase for data
- Redis for caching
- APScheduler for scheduled reports

## 🎯 CORE FEATURES

### 1. Spending Analytics API
**Endpoints**:
- `POST /api/analytics/spending-summary` - Total spend by period
- `POST /api/analytics/spending-by-category` - Breakdown by category
- `POST /api/analytics/spending-by-merchant` - Top merchants
- `POST /api/analytics/spending-trend` - Time series analysis
- `POST /api/analytics/spending-comparison` - Compare periods (YoY, MoM, QoQ)

**Filters**: date range, user, category, merchant, tags, currency

### 2. Predictive Analytics
- **Spending Forecasts**: Predict next month/quarter spending using time series models (ARIMA, Prophet)
- **Budget Recommendations**: Suggest budgets based on historical patterns
- **Anomaly Detection**: Flag unusual purchases (Isolation Forest, Z-score)
- **Category Trends**: Predict emerging spending categories

### 3. Tax Intelligence
- **Tax Deduction Analysis**: Identify potential deductions
- **Category Tax Mapping**: Map to IRS Schedule C categories
- **Missing Receipt Alerts**: Identify gaps in expense coverage
- **Quarterly Reports**: Auto-generate quarterly tax summaries
- **Multi-Jurisdiction**: Support US, Canada (HST/GST), UK (VAT), EU

### 4. Merchant Insights
- **Top Merchants**: Ranked by spend, frequency, average
- **Merchant Trends**: Growing/declining merchant relationships
- **Merchant Categories**: Spending distribution
- **Loyalty Opportunities**: Identify reward program opportunities

### 5. Custom Report Builder
- **Report Types**: Summary, detailed, comparative, forecast
- **Customizable Filters**: All standard filters + saved filter sets
- **Output Formats**: JSON, CSV, Excel, PDF (with charts)
- **Visualizations**: Bar, line, pie, heatmap, scatter
- **Scheduled Reports**: Daily, weekly, monthly, quarterly
- **Email Delivery**: Send reports via email (SendGrid)

### 6. Multi-Currency Analytics
- **Currency Conversion**: Convert to base currency for aggregation
- **Exchange Rate History**: Track rates over time
- **Multi-Currency Reports**: Show original + converted amounts

### 7. Comparative Analytics
- **Period Comparison**: Compare any two time periods
- **User Benchmarking**: Compare user against cohort averages
- **Category Benchmarking**: Industry-standard spending patterns

## 📐 API STRUCTURE

### Request Format
```json
{
  "userId": "user123",
  "startDate": "2025-01-01",
  "endDate": "2025-01-31",
  "currency": "USD",
  "filters": {
    "categories": ["Groceries", "Dining"],
    "merchants": ["Whole Foods"],
    "tags": ["Business"]
  },
  "groupBy": "day|week|month|category|merchant",
  "includeForecasts": true
}
```

### Response Format
```json
{
  "summary": {
    "totalSpend": 1234.56,
    "transactionCount": 45,
    "averageTransaction": 27.43,
    "topCategory": "Groceries",
    "topMerchant": "Whole Foods"
  },
  "timeSeries": [
    {"date": "2025-01-01", "amount": 50.00, "count": 2},
    ...
  ],
  "byCategory": {
    "Groceries": {"amount": 500.00, "count": 20, "percent": 40.5},
    ...
  },
  "forecasts": {
    "nextMonth": 1350.00,
    "confidence": 0.85
  },
  "anomalies": [
    {"date": "2025-01-15", "merchant": "...", "amount": 500.00, "reason": "3x avg"}
  ]
}
```

## 🛠️ IMPLEMENTATION

### Dependencies (requirements.txt)
```
fastapi==0.115.0
uvicorn[standard]==0.30.0
pandas==2.2.0
numpy==2.0.0
scikit-learn==1.5.0
plotly==5.24.0
prophet==1.1.5
redis==5.0.0
APScheduler==3.10.0
python-dotenv==1.0.0
firebase-admin==6.5.0
psycopg2-binary==2.9.0
sendgrid==6.11.0
```

### File Structure
```
citrus-analytics-engine/
├── main.py (FastAPI app)
├── models/ (Pydantic models)
├── services/
│   ├── spending_analytics.py
│   ├── predictive.py
│   ├── tax_intelligence.py
│   ├── merchant_insights.py
│   └── report_builder.py
├── utils/
│   ├── data_fetcher.py (get receipt data)
│   ├── currency_converter.py
│   └── chart_generator.py
├── ml_models/ (trained models)
└── requirements.txt
```

### Key Services

**spending_analytics.py**:
- Aggregate receipts by time/category/merchant
- Calculate totals, averages, trends
- Generate time series data

**predictive.py**:
- Time series forecasting (Prophet, ARIMA)
- Anomaly detection (Isolation Forest)
- Budget recommendations (clustering)

**tax_intelligence.py**:
- Map categories to tax codes
- Identify deductible expenses
- Generate tax reports

**report_builder.py**:
- Build custom reports from templates
- Generate charts (Plotly)
- Export to PDF/Excel
- Schedule and email reports

## ✅ SUCCESS CRITERIA

- [ ] FastAPI app runs on port 8000
- [ ] All spending analytics endpoints functional
- [ ] Predictive models generate forecasts
- [ ] Anomaly detection identifies outliers
- [ ] Tax intelligence maps categories correctly
- [ ] Report builder creates PDF reports with charts
- [ ] Multi-currency conversion works
- [ ] Scheduled reports can be configured
- [ ] Redis caching improves performance
- [ ] Comprehensive error handling
- [ ] API documentation (OpenAPI/Swagger)

## 🎬 COMPLETION PROTOCOL

```bash
cat > .claude-agent-completed << 'EOF'
✅ TASK COMPLETED

Repository: citrus-analytics-engine
Task: Build advanced analytics engine with ML
Completed: $(date -u +"%Y-%m-%d %H:%M:%S UTC")
Agent: Claude Code Web

Features:
- Spending analytics with multiple aggregations
- Predictive forecasting (Prophet/ARIMA)
- Anomaly detection
- Tax intelligence and deduction identification
- Custom report builder with PDF/Excel export
- Multi-currency support
- Scheduled reports with email delivery
- Merchant insights
- API documentation

Next Steps:
1. python -m venv venv && source venv/bin/activate
2. pip install -r requirements.txt
3. cp .env.example .env (configure Firebase/DB)
4. uvicorn main:app --reload --port 8000
5. Visit http://localhost:8000/docs
EOF

git add . && git commit -m "🍊 Complete Citrus Analytics Engine" && git push origin main
```

**Build the analytics brain! 🧠**
