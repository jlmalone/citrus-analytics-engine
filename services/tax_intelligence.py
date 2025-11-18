from typing import List, Dict, Any, Optional
import pandas as pd
from datetime import datetime
from utils.data_fetcher import DataFetcher
from utils.currency_converter import CurrencyConverter
from models.analytics_models import (
    AnalyticsRequest,
    TaxIntelligenceResponse,
    TaxDeduction,
)


class TaxIntelligenceService:
    """
    Provides tax intelligence including deduction identification,
    category mapping, and quarterly reports.
    """

    # Tax category mappings for different jurisdictions
    TAX_CATEGORY_MAPPINGS = {
        "US": {
            "Advertising": {"scheduleC": "8", "deductible": 100},
            "Car and Truck Expenses": {"scheduleC": "9", "deductible": 100},
            "Commissions and Fees": {"scheduleC": "10", "deductible": 100},
            "Office Expenses": {"scheduleC": "18", "deductible": 100},
            "Supplies": {"scheduleC": "22", "deductible": 100},
            "Travel": {"scheduleC": "24a", "deductible": 100},
            "Meals": {"scheduleC": "24b", "deductible": 50},  # 50% deductible
            "Utilities": {"scheduleC": "25", "deductible": 100},
            "Legal and Professional Services": {"scheduleC": "17", "deductible": 100},
            "Rent or Lease": {"scheduleC": "20b", "deductible": 100},
            "Repairs and Maintenance": {"scheduleC": "21", "deductible": 100},
            "Insurance": {"scheduleC": "15", "deductible": 100},
            "Interest": {"scheduleC": "16a", "deductible": 100},
            "Other Expenses": {"scheduleC": "27a", "deductible": 100},
        },
        "CA": {  # Canada
            "Advertising": {"t2125": "8521", "deductible": 100},
            "Meals and Entertainment": {"t2125": "8523", "deductible": 50},
            "Vehicle Expenses": {"t2125": "9281", "deductible": 100},
            "Office Expenses": {"t2125": "8810", "deductible": 100},
            "Travel": {"t2125": "9200", "deductible": 100},
            "Professional Fees": {"t2125": "8860", "deductible": 100},
        },
        "UK": {  # United Kingdom
            "Advertising": {"category": "marketing", "deductible": 100},
            "Travel and Subsistence": {"category": "travel", "deductible": 100},
            "Office Costs": {"category": "premises", "deductible": 100},
            "Professional Fees": {"category": "professional", "deductible": 100},
        }
    }

    # Mapping of expense categories to tax categories
    CATEGORY_TO_TAX = {
        "Groceries": None,  # Generally not deductible unless business-related
        "Dining": "Meals",
        "Transportation": "Car and Truck Expenses",
        "Uber": "Car and Truck Expenses",
        "Gas": "Car and Truck Expenses",
        "Entertainment": "Meals",  # Often 50% deductible
        "Office Supplies": "Office Expenses",
        "Utilities": "Utilities",
        "Internet": "Utilities",
        "Phone": "Utilities",
        "Software": "Office Expenses",
        "Consulting": "Legal and Professional Services",
        "Legal": "Legal and Professional Services",
        "Accounting": "Legal and Professional Services",
        "Marketing": "Advertising",
        "Advertising": "Advertising",
        "Travel": "Travel",
        "Hotel": "Travel",
        "Airfare": "Travel",
        "Rent": "Rent or Lease",
        "Insurance": "Insurance",
        "Healthcare": None,  # Personal, not business deductible
        "Shopping": None,  # Generally personal
        "Education": "Other Expenses",  # May be deductible if business-related
    }

    def __init__(self, data_source: str = "mock", jurisdiction: str = "US"):
        """
        Initialize TaxIntelligenceService.

        Args:
            data_source: Data source type
            jurisdiction: Tax jurisdiction ("US", "CA", "UK", "EU")
        """
        self.data_fetcher = DataFetcher(data_source)
        self.currency_converter = CurrencyConverter()
        self.jurisdiction = jurisdiction

    def get_tax_intelligence(
        self, request: AnalyticsRequest
    ) -> TaxIntelligenceResponse:
        """
        Get comprehensive tax intelligence analysis.

        Args:
            request: Analytics request

        Returns:
            TaxIntelligenceResponse with deductions and quarterly breakdown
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

        # Convert currencies to USD for tax purposes
        if 'currency' in df.columns:
            df = self.currency_converter.convert_dataframe(
                df, 'amount', 'currency', 'USD', 'date'
            )
            amount_col = 'converted_amount'
        else:
            amount_col = 'amount'

        # Identify deductions
        deductions = self._identify_deductions(df, amount_col)

        # Calculate total deductible
        total_deductible = sum(d.potentialDeduction for d in deductions)

        # Find missing receipts
        missing_receipts = self._identify_missing_receipts(df, amount_col)

        # Calculate quarterly breakdown
        quarterly_breakdown = self._calculate_quarterly_breakdown(df, amount_col, deductions)

        return TaxIntelligenceResponse(
            totalDeductible=round(total_deductible, 2),
            deductions=deductions,
            missingReceipts=missing_receipts,
            quarterlyBreakdown=quarterly_breakdown,
            jurisdiction=self.jurisdiction
        )

    def _identify_deductions(
        self, df: pd.DataFrame, amount_col: str
    ) -> List[TaxDeduction]:
        """
        Identify potential tax deductions from transactions.
        """
        if 'category' not in df.columns or df.empty:
            return []

        deductions = []

        # Filter for business expenses (transactions with 'Business' tag)
        if 'tags' in df.columns:
            business_df = df[df['tags'].apply(
                lambda x: 'Business' in x if isinstance(x, list) else False
            )]
        else:
            # If no tags, assume certain categories are business-related
            business_categories = [
                'Office Supplies', 'Software', 'Consulting', 'Marketing',
                'Legal', 'Accounting', 'Advertising', 'Travel', 'Utilities'
            ]
            business_df = df[df['category'].isin(business_categories)]

        # Group by category
        for category, group in business_df.groupby('category'):
            tax_category = self.CATEGORY_TO_TAX.get(category)

            if tax_category and tax_category in self.TAX_CATEGORY_MAPPINGS.get(self.jurisdiction, {}):
                tax_info = self.TAX_CATEGORY_MAPPINGS[self.jurisdiction][tax_category]
                deductible_percent = tax_info['deductible']

                total_amount = group[amount_col].sum()
                potential_deduction = total_amount * (deductible_percent / 100)

                deductions.append(TaxDeduction(
                    category=category,
                    amount=round(total_amount, 2),
                    taxCategory=tax_category,
                    deductiblePercent=deductible_percent,
                    potentialDeduction=round(potential_deduction, 2)
                ))

        # Sort by potential deduction (descending)
        deductions.sort(key=lambda x: x.potentialDeduction, reverse=True)

        return deductions

    def _identify_missing_receipts(
        self, df: pd.DataFrame, amount_col: str
    ) -> List[Dict[str, Any]]:
        """
        Identify transactions that may need receipts for tax purposes.
        Typically, transactions over a certain threshold require receipts.
        """
        # IRS threshold for receipt requirement is typically $75
        threshold = 75.0

        missing_receipts = []

        # Filter for high-value business transactions
        if 'tags' in df.columns:
            business_df = df[df['tags'].apply(
                lambda x: 'Business' in x if isinstance(x, list) else False
            )]
        else:
            business_df = df

        high_value = business_df[business_df[amount_col] >= threshold]

        for _, row in high_value.iterrows():
            missing_receipts.append({
                'date': str(row['date']),
                'merchant': row.get('merchant', 'Unknown'),
                'category': row.get('category', 'Unknown'),
                'amount': round(row[amount_col], 2),
                'reason': f'Amount ≥ ${threshold} requires receipt'
            })

        # Limit to most recent 20
        missing_receipts.sort(key=lambda x: x['date'], reverse=True)
        return missing_receipts[:20]

    def _calculate_quarterly_breakdown(
        self, df: pd.DataFrame, amount_col: str, deductions: List[TaxDeduction]
    ) -> Dict[str, float]:
        """
        Calculate quarterly breakdown of deductible expenses.
        """
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])

        # Get deductible categories
        deductible_categories = {d.category for d in deductions}

        # Filter for deductible transactions
        deductible_df = df[df['category'].isin(deductible_categories)]

        # Extract quarter
        deductible_df['quarter'] = deductible_df['date'].dt.to_period('Q')

        # Group by quarter
        quarterly = deductible_df.groupby('quarter')[amount_col].sum()

        # Format as Q1 2025, Q2 2025, etc.
        quarterly_breakdown = {}
        for quarter, amount in quarterly.items():
            quarter_str = f"Q{quarter.quarter} {quarter.year}"
            quarterly_breakdown[quarter_str] = round(amount, 2)

        return quarterly_breakdown

    def map_category_to_tax_form(
        self, category: str, jurisdiction: str = None
    ) -> Optional[Dict[str, Any]]:
        """
        Map an expense category to tax form fields.

        Args:
            category: Expense category
            jurisdiction: Tax jurisdiction (defaults to instance jurisdiction)

        Returns:
            Dictionary with tax form mapping or None
        """
        jurisdiction = jurisdiction or self.jurisdiction

        # Get tax category
        tax_category = self.CATEGORY_TO_TAX.get(category)

        if not tax_category:
            return None

        # Get tax form information
        tax_info = self.TAX_CATEGORY_MAPPINGS.get(jurisdiction, {}).get(tax_category)

        if not tax_info:
            return None

        return {
            'category': category,
            'taxCategory': tax_category,
            'jurisdiction': jurisdiction,
            **tax_info
        }

    def generate_schedule_c_summary(
        self, deductions: List[TaxDeduction]
    ) -> Dict[str, float]:
        """
        Generate a summary formatted for IRS Schedule C.

        Args:
            deductions: List of tax deductions

        Returns:
            Dictionary mapping Schedule C line numbers to amounts
        """
        if self.jurisdiction != "US":
            return {}

        schedule_c = {}

        for deduction in deductions:
            tax_info = self.TAX_CATEGORY_MAPPINGS["US"].get(deduction.taxCategory, {})
            line_number = tax_info.get("scheduleC")

            if line_number:
                if line_number in schedule_c:
                    schedule_c[line_number] += deduction.potentialDeduction
                else:
                    schedule_c[line_number] = deduction.potentialDeduction

        # Round all amounts
        schedule_c = {k: round(v, 2) for k, v in schedule_c.items()}

        return schedule_c

    def _empty_response(self) -> TaxIntelligenceResponse:
        """Return empty response when no data is available"""
        return TaxIntelligenceResponse(
            totalDeductible=0.0,
            deductions=[],
            missingReceipts=[],
            quarterlyBreakdown={},
            jurisdiction=self.jurisdiction
        )
