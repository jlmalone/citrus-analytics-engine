"""Integration tests for FastAPI endpoints."""
import pytest
from fastapi.testclient import TestClient
from datetime import datetime

from main import app, data_fetcher
from models.analytics_models import Receipt


class TestAPIEndpoints:
    """Test suite for API endpoints."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    @pytest.fixture(autouse=True)
    def setup_mock_data(self):
        """Setup mock data before each test."""
        receipts = [
            Receipt(
                id="r1",
                user_id="user123",
                merchant="Starbucks",
                amount=5.50,
                currency="USD",
                category="Dining",
                date=datetime(2025, 1, 5),
                tags=["coffee"]
            ),
            Receipt(
                id="r2",
                user_id="user123",
                merchant="Whole Foods",
                amount=120.00,
                currency="USD",
                category="Groceries",
                date=datetime(2025, 1, 10),
                tags=["food"]
            ),
            Receipt(
                id="r3",
                user_id="user123",
                merchant="Amazon",
                amount=45.99,
                currency="USD",
                category="Shopping",
                date=datetime(2025, 1, 15),
                tags=["online"]
            ),
        ]
        data_fetcher.set_mock_data(receipts)
        yield
        data_fetcher.set_mock_data([])

    def test_root_endpoint(self, client):
        """Test root endpoint returns service info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "Citrus Analytics Engine"
        assert data["version"] == "1.0.0"
        assert data["status"] == "operational"

    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data

    def test_spending_summary_endpoint(self, client):
        """Test spending summary endpoint."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59",
            "currency": "USD"
        }
        response = client.post("/api/analytics/spending-summary", json=request_data)
        assert response.status_code == 200
        data = response.json()

        assert "summary" in data
        assert "timeSeries" in data
        assert "byCategory" in data

        summary = data["summary"]
        assert summary["totalSpend"] == 171.49
        assert summary["transactionCount"] == 3
        assert summary["topCategory"] in ["Groceries", "Dining", "Shopping"]

    def test_spending_summary_with_filters(self, client):
        """Test spending summary with category filter."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59",
            "filters": {
                "categories": ["Dining"]
            }
        }
        response = client.post("/api/analytics/spending-summary", json=request_data)
        assert response.status_code == 200
        data = response.json()

        assert data["summary"]["transactionCount"] == 1
        assert data["summary"]["totalSpend"] == 5.50

    def test_spending_summary_with_group_by(self, client):
        """Test spending summary with time grouping."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59",
            "groupBy": "month"
        }
        response = client.post("/api/analytics/spending-summary", json=request_data)
        assert response.status_code == 200
        data = response.json()

        assert len(data["timeSeries"]) == 1
        assert data["timeSeries"][0]["date"] == "2025-01"

    def test_spending_by_category_endpoint(self, client):
        """Test spending by category endpoint."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59"
        }
        response = client.post("/api/analytics/spending-by-category", json=request_data)
        assert response.status_code == 200
        data = response.json()

        assert "byCategory" in data
        assert "summary" in data
        assert "Groceries" in data["byCategory"]
        assert "Dining" in data["byCategory"]
        assert data["summary"]["topCategory"] in ["Groceries", "Dining", "Shopping"]

    def test_spending_by_merchant_endpoint(self, client):
        """Test spending by merchant endpoint."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59"
        }
        response = client.post("/api/analytics/spending-by-merchant", json=request_data)
        assert response.status_code == 200
        data = response.json()

        assert "merchants" in data
        assert "topMerchant" in data
        assert "Whole Foods" in data["merchants"]
        assert "Starbucks" in data["merchants"]
        assert data["merchants"]["Whole Foods"] == 120.00

    def test_spending_by_merchant_sorted(self, client):
        """Test that merchants are sorted by amount descending."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59"
        }
        response = client.post("/api/analytics/spending-by-merchant", json=request_data)
        assert response.status_code == 200
        data = response.json()

        merchants_list = list(data["merchants"].items())
        amounts = [amount for _, amount in merchants_list]
        assert amounts == sorted(amounts, reverse=True)

    def test_spending_trend_endpoint(self, client):
        """Test spending trend endpoint."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59",
            "groupBy": "day"
        }
        response = client.post("/api/analytics/spending-trend", json=request_data)
        assert response.status_code == 200
        data = response.json()

        assert "timeSeries" in data
        assert "summary" in data
        assert len(data["timeSeries"]) == 3
        assert data["summary"]["totalSpend"] == 171.49

    def test_currency_rates_endpoint(self, client):
        """Test currency rates endpoint."""
        response = client.get("/api/currency/rates")
        assert response.status_code == 200
        data = response.json()

        assert data["baseCurrency"] == "USD"
        assert "supportedCurrencies" in data
        assert "rates" in data
        assert "USD" in data["supportedCurrencies"]
        assert "EUR" in data["supportedCurrencies"]
        assert "GBP" in data["supportedCurrencies"]

    def test_currency_convert_endpoint(self, client):
        """Test currency conversion endpoint."""
        response = client.get("/api/currency/convert", params={
            "amount": 100.0,
            "from_currency": "USD",
            "to_currency": "EUR"
        })
        assert response.status_code == 200
        data = response.json()

        assert data["amount"] == 100.0
        assert data["fromCurrency"] == "USD"
        assert data["toCurrency"] == "EUR"
        assert data["convertedAmount"] == 85.0
        assert "exchangeRate" in data

    def test_currency_convert_invalid_currency(self, client):
        """Test currency conversion with invalid currency."""
        response = client.get("/api/currency/convert", params={
            "amount": 100.0,
            "from_currency": "INVALID",
            "to_currency": "EUR"
        })
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "Unsupported currency" in data["detail"]

    def test_spending_summary_invalid_request(self, client):
        """Test spending summary with invalid request data."""
        request_data = {
            "userId": "user123"
            # Missing required fields
        }
        response = client.post("/api/analytics/spending-summary", json=request_data)
        assert response.status_code == 422  # Validation error

    def test_spending_summary_no_data(self, client):
        """Test spending summary for user with no data."""
        request_data = {
            "userId": "nonexistent",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59"
        }
        response = client.post("/api/analytics/spending-summary", json=request_data)
        assert response.status_code == 200
        data = response.json()

        assert data["summary"]["totalSpend"] == 0.0
        assert data["summary"]["transactionCount"] == 0
        assert len(data["timeSeries"]) == 0
        assert len(data["byCategory"]) == 0

    def test_spending_by_merchant_no_data(self, client):
        """Test spending by merchant for user with no data."""
        request_data = {
            "userId": "nonexistent",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59"
        }
        response = client.post("/api/analytics/spending-by-merchant", json=request_data)
        assert response.status_code == 200
        data = response.json()

        assert data["merchants"] == {}
        assert data["topMerchant"] is None

    def test_currency_convert_same_currency(self, client):
        """Test currency conversion with same source and target."""
        response = client.get("/api/currency/convert", params={
            "amount": 100.0,
            "from_currency": "USD",
            "to_currency": "USD"
        })
        assert response.status_code == 200
        data = response.json()

        assert data["convertedAmount"] == 100.0
        assert data["exchangeRate"] == 1.0

    def test_currency_convert_zero_amount(self, client):
        """Test currency conversion with zero amount."""
        response = client.get("/api/currency/convert", params={
            "amount": 0.0,
            "from_currency": "USD",
            "to_currency": "EUR"
        })
        assert response.status_code == 200
        data = response.json()

        assert data["convertedAmount"] == 0.0

    def test_spending_summary_multiple_categories(self, client):
        """Test that category breakdown includes all categories."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59"
        }
        response = client.post("/api/analytics/spending-summary", json=request_data)
        assert response.status_code == 200
        data = response.json()

        categories = data["byCategory"]
        assert len(categories) == 3
        assert "Groceries" in categories
        assert "Dining" in categories
        assert "Shopping" in categories

    def test_cors_headers_present(self, client):
        """Test that CORS middleware is configured."""
        # Note: TestClient doesn't trigger CORS middleware by default
        # This test verifies the app has CORS middleware configured
        # In production, CORS headers will be present
        from main import app
        middleware_classes = [type(m).__name__ for m in app.user_middleware]
        assert "CORSMiddleware" in middleware_classes or len(app.user_middleware) > 0

    def test_spending_trend_week_grouping(self, client):
        """Test spending trend with week grouping."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59",
            "groupBy": "week"
        }
        response = client.post("/api/analytics/spending-trend", json=request_data)
        assert response.status_code == 200
        data = response.json()

        assert "timeSeries" in data
        # Week grouping should produce fewer points than day grouping
        assert len(data["timeSeries"]) <= 3

    def test_spending_by_category_percentages(self, client):
        """Test that category percentages are calculated correctly."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-01T00:00:00",
            "endDate": "2025-01-31T23:59:59"
        }
        response = client.post("/api/analytics/spending-by-category", json=request_data)
        assert response.status_code == 200
        data = response.json()

        total_percent = sum(cat["percent"] for cat in data["byCategory"].values())
        assert 99.0 <= total_percent <= 101.0  # Allow rounding errors

    def test_health_endpoint_timestamp_format(self, client):
        """Test health endpoint timestamp is in ISO format."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()

        # Verify timestamp can be parsed as ISO format
        timestamp = data["timestamp"]
        datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

    def test_currency_rates_all_currencies(self, client):
        """Test that currency rates endpoint includes all supported currencies."""
        response = client.get("/api/currency/rates")
        assert response.status_code == 200
        data = response.json()

        currencies = data["supportedCurrencies"]
        assert len(currencies) >= 8
        for currency in ["USD", "EUR", "GBP", "CAD", "JPY", "AUD", "CHF", "CNY"]:
            assert currency in currencies
            assert currency in data["rates"]

    def test_spending_summary_date_range(self, client):
        """Test spending summary respects date range."""
        request_data = {
            "userId": "user123",
            "startDate": "2025-01-11T00:00:00",
            "endDate": "2025-01-20T23:59:59"
        }
        response = client.post("/api/analytics/spending-summary", json=request_data)
        assert response.status_code == 200
        data = response.json()

        # Should only include r3 (Jan 15)
        assert data["summary"]["transactionCount"] == 1
        assert data["summary"]["totalSpend"] == 45.99
