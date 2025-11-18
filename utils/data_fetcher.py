import os
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd


class DataFetcher:
    """
    Fetches receipt/transaction data from various data sources.
    Supports Firebase, PostgreSQL, and mock data for testing.
    """

    def __init__(self, data_source: str = "mock"):
        """
        Initialize DataFetcher with specified data source.

        Args:
            data_source: "firebase", "postgres", or "mock"
        """
        self.data_source = data_source
        self._init_connection()

    def _init_connection(self):
        """Initialize connection to data source"""
        if self.data_source == "firebase":
            try:
                import firebase_admin
                from firebase_admin import credentials, firestore

                # Initialize Firebase if not already done
                if not firebase_admin._apps:
                    cred_path = os.getenv("FIREBASE_CREDENTIALS_PATH")
                    if cred_path:
                        cred = credentials.Certificate(cred_path)
                        firebase_admin.initialize_app(cred)

                self.db = firestore.client()
            except Exception as e:
                print(f"Firebase initialization failed: {e}. Falling back to mock data.")
                self.data_source = "mock"

        elif self.data_source == "postgres":
            try:
                import psycopg2

                self.conn = psycopg2.connect(
                    host=os.getenv("POSTGRES_HOST", "localhost"),
                    database=os.getenv("POSTGRES_DB", "citrus"),
                    user=os.getenv("POSTGRES_USER", "postgres"),
                    password=os.getenv("POSTGRES_PASSWORD", "")
                )
            except Exception as e:
                print(f"PostgreSQL connection failed: {e}. Falling back to mock data.")
                self.data_source = "mock"

    def fetch_transactions(
        self,
        user_id: str,
        start_date: str,
        end_date: str,
        filters: Optional[Dict[str, Any]] = None
    ) -> pd.DataFrame:
        """
        Fetch transactions for a user within date range.

        Args:
            user_id: User identifier
            start_date: Start date (ISO format)
            end_date: End date (ISO format)
            filters: Optional filters (categories, merchants, tags, etc.)

        Returns:
            DataFrame with transaction data
        """
        if self.data_source == "firebase":
            return self._fetch_from_firebase(user_id, start_date, end_date, filters)
        elif self.data_source == "postgres":
            return self._fetch_from_postgres(user_id, start_date, end_date, filters)
        else:
            return self._generate_mock_data(user_id, start_date, end_date, filters)

    def _fetch_from_firebase(
        self, user_id: str, start_date: str, end_date: str, filters: Optional[Dict]
    ) -> pd.DataFrame:
        """Fetch from Firebase Firestore"""
        try:
            receipts_ref = self.db.collection("receipts")
            query = receipts_ref.where("userId", "==", user_id)
            query = query.where("date", ">=", start_date)
            query = query.where("date", "<=", end_date)

            docs = query.stream()
            data = [doc.to_dict() for doc in docs]

            df = pd.DataFrame(data)
            return self._apply_filters(df, filters)
        except Exception as e:
            print(f"Error fetching from Firebase: {e}")
            return pd.DataFrame()

    def _fetch_from_postgres(
        self, user_id: str, start_date: str, end_date: str, filters: Optional[Dict]
    ) -> pd.DataFrame:
        """Fetch from PostgreSQL"""
        try:
            query = """
                SELECT * FROM transactions
                WHERE user_id = %s
                AND date >= %s
                AND date <= %s
            """

            df = pd.read_sql_query(
                query, self.conn, params=(user_id, start_date, end_date)
            )
            return self._apply_filters(df, filters)
        except Exception as e:
            print(f"Error fetching from PostgreSQL: {e}")
            return pd.DataFrame()

    def _generate_mock_data(
        self, user_id: str, start_date: str, end_date: str, filters: Optional[Dict]
    ) -> pd.DataFrame:
        """Generate mock transaction data for testing"""
        import numpy as np

        # Parse dates
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)

        # Generate date range
        dates = pd.date_range(start=start, end=end, freq='D')

        # Common categories and merchants
        categories = [
            "Groceries", "Dining", "Transportation", "Entertainment",
            "Shopping", "Healthcare", "Utilities", "Travel", "Education", "Other"
        ]
        merchants = [
            "Whole Foods", "Trader Joe's", "Starbucks", "Amazon",
            "Target", "Uber", "Shell Gas", "Netflix", "CVS Pharmacy",
            "Home Depot", "Best Buy", "Chipotle", "McDonald's"
        ]

        # Generate random transactions
        num_transactions = np.random.randint(50, 200)

        data = {
            "userId": [user_id] * num_transactions,
            "date": np.random.choice(dates.astype(str), num_transactions),
            "merchant": np.random.choice(merchants, num_transactions),
            "category": np.random.choice(categories, num_transactions),
            "amount": np.random.uniform(5.0, 500.0, num_transactions).round(2),
            "currency": ["USD"] * num_transactions,
            "tags": [["Business"] if np.random.random() > 0.7 else [] for _ in range(num_transactions)],
            "description": ["Purchase"] * num_transactions,
        }

        df = pd.DataFrame(data)
        return self._apply_filters(df, filters)

    def _apply_filters(
        self, df: pd.DataFrame, filters: Optional[Dict]
    ) -> pd.DataFrame:
        """Apply filters to DataFrame"""
        if df.empty or not filters:
            return df

        if filters.get("categories"):
            df = df[df["category"].isin(filters["categories"])]

        if filters.get("merchants"):
            df = df[df["merchant"].isin(filters["merchants"])]

        if filters.get("tags"):
            # Filter by tags (assuming tags is a list column)
            df = df[df["tags"].apply(
                lambda x: any(tag in x for tag in filters["tags"])
            )]

        if filters.get("minAmount") is not None:
            df = df[df["amount"] >= filters["minAmount"]]

        if filters.get("maxAmount") is not None:
            df = df[df["amount"] <= filters["maxAmount"]]

        return df

    def close(self):
        """Close database connections"""
        if self.data_source == "postgres" and hasattr(self, 'conn'):
            self.conn.close()
