# 🍊 Citrus Analytics Engine

Advanced analytics engine providing enterprise-grade business intelligence, predictive analytics, and automated reporting for the Citrus platform.

## 🌟 Features

### 📊 Spending Analytics
- **Comprehensive Summary**: Total spend, transaction counts, averages
- **Category Breakdown**: Detailed spending by category with percentages
- **Merchant Analysis**: Top merchants by spend and frequency
- **Time Series**: Daily, weekly, monthly spending trends
- **Period Comparison**: YoY, MoM, QoQ comparisons

### 🔮 Predictive Analytics
- **Spending Forecasts**: ML-powered predictions for next month/quarter
- **Anomaly Detection**: Identify unusual transactions using Isolation Forest
- **Budget Recommendations**: Data-driven budget suggestions by category
- **Trend Analysis**: Identify emerging spending categories

### 💼 Tax Intelligence
- **Deduction Identification**: Automatically identify tax-deductible expenses
- **Multi-Jurisdiction Support**: US (Schedule C), Canada (T2125), UK, EU
- **Category Mapping**: Map expenses to IRS/CRA tax form categories
- **Quarterly Reports**: Automated quarterly tax summaries
- **Missing Receipt Alerts**: Flag transactions requiring documentation

### 🏪 Merchant Insights
- **Top Merchants**: Ranked by spend, frequency, and average transaction
- **Merchant Trends**: Identify growing/declining merchant relationships
- **Category Distribution**: Understand spending patterns
- **Loyalty Opportunities**: Discover reward program opportunities

### 📑 Custom Report Builder
- **Multiple Formats**: JSON, CSV, Excel, PDF with charts
- **Report Types**: Summary, Detailed, Comparative, Forecast
- **Visualizations**: Interactive charts with Plotly
- **Scheduled Reports**: Daily, weekly, monthly, quarterly automation
- **Email Delivery**: Automated report distribution

### 🌍 Multi-Currency Support
- **Automatic Conversion**: Convert all amounts to base currency
- **Historical Rates**: Support for date-specific exchange rates
- **Multiple Currencies**: USD, EUR, GBP, CAD, AUD, JPY, CNY, INR

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or higher
- pip or pipenv
- (Optional) PostgreSQL or Firebase for data storage
- (Optional) Redis for caching

### Installation

1. **Clone the repository**
```bash
cd citrus-analytics-engine
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Run the server**
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --port 8000
```

6. **Access the API**
- API Documentation: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

## 📖 API Documentation

### Spending Analytics Endpoints

#### POST `/api/analytics/spending-summary`
Get comprehensive spending summary with time series and breakdowns.

**Request:**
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
  "groupBy": "day",
  "includeForecasts": true
}
```

#### POST `/api/analytics/spending-by-category`
Get spending breakdown by category.

#### POST `/api/analytics/spending-by-merchant`
Get top merchants analysis.

#### POST `/api/analytics/spending-trend`
Get spending trend with direction analysis.

#### POST `/api/analytics/spending-comparison`
Compare two time periods (YoY, MoM, QoQ).

### Predictive Analytics Endpoints

#### POST `/api/analytics/predictive`
Get forecasts, anomalies, and budget recommendations.

### Tax Intelligence Endpoints

#### POST `/api/analytics/tax-intelligence`
Get tax deductions and quarterly breakdown.

### Merchant Insights Endpoints

#### POST `/api/analytics/merchant-insights`
Get merchant trends and loyalty opportunities.

### Report Builder Endpoints

#### POST `/api/reports/build`
Build custom report with specified format.

**Request:**
```json
{
  "userId": "user123",
  "reportType": "summary",
  "startDate": "2025-01-01",
  "endDate": "2025-01-31",
  "outputFormat": "pdf",
  "includeCharts": true
}
```

#### POST `/api/reports/schedule`
Schedule recurring report delivery.

### Dashboard Endpoint

#### POST `/api/analytics/dashboard`
Get comprehensive analytics dashboard with all metrics.

## 🛠️ Configuration

### Data Sources

The engine supports multiple data sources:

**Mock Data (Default)**
```env
DATA_SOURCE=mock
```
Generates random transaction data for testing.

**Firebase**
```env
DATA_SOURCE=firebase
FIREBASE_CREDENTIALS_PATH=/path/to/firebase-credentials.json
```

**PostgreSQL**
```env
DATA_SOURCE=postgres
POSTGRES_HOST=localhost
POSTGRES_DB=citrus
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
```

### Tax Jurisdictions

Set your tax jurisdiction for accurate deduction mapping:
```env
TAX_JURISDICTION=US  # Options: US, CA, UK, EU
```

## 📂 Project Structure

```
citrus-analytics-engine/
├── main.py                    # FastAPI application
├── models/
│   ├── __init__.py
│   └── analytics_models.py    # Pydantic models
├── services/
│   ├── __init__.py
│   ├── spending_analytics.py  # Spending analytics service
│   ├── predictive.py          # Predictive analytics service
│   ├── tax_intelligence.py    # Tax intelligence service
│   ├── merchant_insights.py   # Merchant insights service
│   └── report_builder.py      # Report builder service
├── utils/
│   ├── __init__.py
│   ├── data_fetcher.py        # Data fetching utility
│   ├── currency_converter.py  # Currency conversion
│   └── chart_generator.py     # Chart generation
├── ml_models/                 # Trained ML models (if any)
├── generated_reports/         # Generated report files
├── requirements.txt           # Python dependencies
├── .env.example              # Environment configuration template
└── README.md                 # This file
```

## 🧪 Example Usage

### Python Request Example
```python
import requests

# Get spending summary
response = requests.post(
    "http://localhost:8000/api/analytics/spending-summary",
    json={
        "userId": "user123",
        "startDate": "2025-01-01",
        "endDate": "2025-01-31",
        "currency": "USD",
        "groupBy": "week"
    }
)

data = response.json()
print(f"Total Spend: ${data['summary']['totalSpend']}")
```

### cURL Example
```bash
curl -X POST "http://localhost:8000/api/analytics/spending-summary" \
  -H "Content-Type: application/json" \
  -d '{
    "userId": "user123",
    "startDate": "2025-01-01",
    "endDate": "2025-01-31",
    "currency": "USD"
  }'
```

## 🔧 Development

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black .
```

### Linting
```bash
flake8 .
```

## 📊 Performance

- **Caching**: Redis integration for improved performance
- **Async Processing**: FastAPI with async/await support
- **Optimized Queries**: Efficient data aggregation
- **Pagination**: Support for large datasets

## 🔐 Security

- **Input Validation**: Pydantic models for request validation
- **Error Handling**: Comprehensive error handling and logging
- **CORS Configuration**: Configurable CORS policies
- **Environment Variables**: Sensitive data in environment variables

## 🤝 Contributing

This is an enterprise analytics engine for the Citrus platform. For contributions:

1. Follow the existing code structure
2. Add tests for new features
3. Update documentation
4. Follow Python PEP 8 style guidelines

## 📄 License

Part of the Citrus Enterprise Platform.

## 🆘 Support

For issues or questions:
- Check the API documentation at `/docs`
- Review the health check endpoint at `/health`
- Verify environment configuration in `.env`

## 🎯 Roadmap

- [ ] Real-time analytics with WebSocket support
- [ ] Advanced ML models (ARIMA, Prophet integration)
- [ ] Custom visualization builder
- [ ] Data export to cloud storage (S3, GCS)
- [ ] Advanced caching with Redis
- [ ] GraphQL API support
- [ ] Mobile-optimized endpoints

---

Built with ❤️ for the Citrus Platform
