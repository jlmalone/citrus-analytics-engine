from typing import Dict, Any, Optional, List
import pandas as pd
from datetime import datetime
import json
import os
from io import BytesIO
import uuid
from utils.data_fetcher import DataFetcher
from utils.currency_converter import CurrencyConverter
from utils.chart_generator import ChartGenerator
from models.analytics_models import ReportRequest, ReportResponse, ReportType, OutputFormat


class ReportBuilderService:
    """
    Builds custom reports with various formats and visualizations.
    Supports scheduling and email delivery.
    """

    def __init__(self, data_source: str = "mock"):
        """
        Initialize ReportBuilderService.

        Args:
            data_source: Data source type
        """
        self.data_fetcher = DataFetcher(data_source)
        self.currency_converter = CurrencyConverter()
        self.chart_generator = ChartGenerator()
        self.reports_dir = "generated_reports"

        # Create reports directory if it doesn't exist
        os.makedirs(self.reports_dir, exist_ok=True)

    def build_report(self, request: ReportRequest) -> ReportResponse:
        """
        Build a custom report based on request parameters.

        Args:
            request: Report request with type, filters, and output format

        Returns:
            ReportResponse with generated report data
        """
        # Fetch transaction data
        df = self.data_fetcher.fetch_transactions(
            user_id=request.userId,
            start_date=request.startDate,
            end_date=request.endDate,
            filters=request.filters.dict() if request.filters else None
        )

        # Convert currencies
        if not df.empty and 'currency' in df.columns:
            df = self.currency_converter.convert_dataframe(
                df, 'amount', 'currency', 'USD', 'date'
            )
            amount_col = 'converted_amount'
        else:
            amount_col = 'amount' if not df.empty else 'amount'

        # Generate report data based on type
        if request.reportType == ReportType.SUMMARY:
            report_data = self._build_summary_report(df, amount_col)
        elif request.reportType == ReportType.DETAILED:
            report_data = self._build_detailed_report(df, amount_col)
        elif request.reportType == ReportType.COMPARATIVE:
            report_data = self._build_comparative_report(df, amount_col, request)
        elif request.reportType == ReportType.FORECAST:
            report_data = self._build_forecast_report(df, amount_col)
        else:
            report_data = {}

        # Generate charts if requested
        charts = []
        if request.includeCharts and not df.empty:
            charts = self._generate_charts(df, amount_col, request.reportType)

        # Add charts to report data
        if charts:
            report_data['charts'] = charts

        # Generate report ID
        report_id = str(uuid.uuid4())

        # Export to requested format
        download_url = None
        if request.outputFormat != OutputFormat.JSON:
            download_url = self._export_report(
                report_id,
                report_data,
                request.outputFormat,
                request.includeCharts
            )

        return ReportResponse(
            reportId=report_id,
            reportType=request.reportType.value,
            generatedAt=datetime.now().isoformat(),
            data=report_data,
            downloadUrl=download_url,
            scheduled=request.scheduleFrequency is not None
        )

    def _build_summary_report(
        self, df: pd.DataFrame, amount_col: str
    ) -> Dict[str, Any]:
        """Build a summary report with key metrics"""
        if df.empty:
            return {
                'summary': {
                    'totalSpend': 0,
                    'transactionCount': 0,
                    'averageTransaction': 0
                }
            }

        total_spend = df[amount_col].sum()
        transaction_count = len(df)
        average_transaction = df[amount_col].mean()

        # Top category
        top_category = None
        if 'category' in df.columns:
            top_category = df.groupby('category')[amount_col].sum().idxmax()

        # Top merchant
        top_merchant = None
        if 'merchant' in df.columns:
            top_merchant = df.groupby('merchant')[amount_col].sum().idxmax()

        # Category breakdown
        category_breakdown = {}
        if 'category' in df.columns:
            for category, group in df.groupby('category'):
                category_breakdown[category] = round(group[amount_col].sum(), 2)

        return {
            'summary': {
                'totalSpend': round(total_spend, 2),
                'transactionCount': transaction_count,
                'averageTransaction': round(average_transaction, 2),
                'topCategory': top_category,
                'topMerchant': top_merchant
            },
            'categoryBreakdown': category_breakdown,
            'dateRange': {
                'start': df['date'].min(),
                'end': df['date'].max()
            }
        }

    def _build_detailed_report(
        self, df: pd.DataFrame, amount_col: str
    ) -> Dict[str, Any]:
        """Build a detailed report with all transactions"""
        if df.empty:
            return {'transactions': [], 'summary': {}}

        # Get summary
        summary = self._build_summary_report(df, amount_col)

        # Get all transactions
        transactions = []
        for _, row in df.iterrows():
            transactions.append({
                'date': str(row['date']),
                'merchant': row.get('merchant', 'Unknown'),
                'category': row.get('category', 'Unknown'),
                'amount': round(row[amount_col], 2),
                'description': row.get('description', ''),
                'tags': row.get('tags', [])
            })

        return {
            **summary,
            'transactions': transactions,
            'transactionCount': len(transactions)
        }

    def _build_comparative_report(
        self, df: pd.DataFrame, amount_col: str, request: ReportRequest
    ) -> Dict[str, Any]:
        """Build a comparative report comparing current period to previous"""
        if df.empty:
            return {'comparison': {}}

        # Calculate current period metrics
        current_summary = self._build_summary_report(df, amount_col)

        # For comparison, we would need to fetch previous period data
        # For now, return current period data with structure for comparison
        return {
            'currentPeriod': current_summary,
            'comparison': {
                'note': 'Comparative analysis requires additional period data'
            }
        }

    def _build_forecast_report(
        self, df: pd.DataFrame, amount_col: str
    ) -> Dict[str, Any]:
        """Build a forecast report with predictive analytics"""
        if df.empty:
            return {'forecast': {}}

        # Get summary
        summary = self._build_summary_report(df, amount_col)

        # Calculate simple forecast
        df_sorted = df.copy()
        df_sorted['date'] = pd.to_datetime(df_sorted['date'])
        df_sorted = df_sorted.sort_values('date')

        # Daily average
        daily_avg = df_sorted.groupby(df_sorted['date'].dt.date)[amount_col].sum().mean()

        forecast = {
            'nextWeek': round(daily_avg * 7, 2),
            'nextMonth': round(daily_avg * 30, 2),
            'nextQuarter': round(daily_avg * 90, 2),
            'dailyAverage': round(daily_avg, 2)
        }

        return {
            **summary,
            'forecast': forecast
        }

    def _generate_charts(
        self, df: pd.DataFrame, amount_col: str, report_type: ReportType
    ) -> List[Dict[str, Any]]:
        """Generate charts for the report"""
        charts = []

        # Time series chart
        if not df.empty:
            df_sorted = df.copy()
            df_sorted['date'] = pd.to_datetime(df_sorted['date'])
            daily_spending = df_sorted.groupby(df_sorted['date'].dt.date)[amount_col].sum().reset_index()
            daily_spending.columns = ['date', 'amount']
            daily_spending['date'] = daily_spending['date'].astype(str)

            time_series_fig = self.chart_generator.create_time_series_chart(
                daily_spending.to_dict('records'),
                title="Daily Spending Trend"
            )
            charts.append({
                'type': 'time_series',
                'title': 'Daily Spending Trend',
                'html': self.chart_generator.to_html(time_series_fig)
            })

        # Category breakdown chart
        if 'category' in df.columns and not df.empty:
            category_data = {}
            for category, group in df.groupby('category'):
                total = group[amount_col].sum()
                category_data[category] = {
                    'amount': total,
                    'count': len(group),
                    'percent': 0  # Will be calculated in chart generator
                }

            category_fig = self.chart_generator.create_category_breakdown_chart(
                category_data,
                chart_type="pie",
                title="Spending by Category"
            )
            charts.append({
                'type': 'category_breakdown',
                'title': 'Spending by Category',
                'html': self.chart_generator.to_html(category_fig)
            })

        # Merchant chart
        if 'merchant' in df.columns and not df.empty:
            merchant_data = {}
            for merchant, group in df.groupby('merchant'):
                merchant_data[merchant] = {
                    'totalSpend': group[amount_col].sum(),
                    'transactionCount': len(group)
                }

            merchant_fig = self.chart_generator.create_merchant_chart(
                merchant_data,
                top_n=10,
                title="Top Merchants"
            )
            charts.append({
                'type': 'merchant',
                'title': 'Top Merchants',
                'html': self.chart_generator.to_html(merchant_fig)
            })

        return charts

    def _export_report(
        self,
        report_id: str,
        report_data: Dict[str, Any],
        output_format: OutputFormat,
        include_charts: bool
    ) -> str:
        """
        Export report to specified format.

        Args:
            report_id: Report identifier
            report_data: Report data
            output_format: Output format (CSV, Excel, PDF)
            include_charts: Include charts in export

        Returns:
            URL or path to exported file
        """
        if output_format == OutputFormat.CSV:
            return self._export_to_csv(report_id, report_data)
        elif output_format == OutputFormat.EXCEL:
            return self._export_to_excel(report_id, report_data, include_charts)
        elif output_format == OutputFormat.PDF:
            return self._export_to_pdf(report_id, report_data, include_charts)
        else:
            return ""

    def _export_to_csv(self, report_id: str, report_data: Dict[str, Any]) -> str:
        """Export report to CSV format"""
        try:
            # Extract transactions if available
            transactions = report_data.get('transactions', [])

            if transactions:
                df = pd.DataFrame(transactions)
            else:
                # Create summary CSV
                summary = report_data.get('summary', {})
                df = pd.DataFrame([summary])

            file_path = os.path.join(self.reports_dir, f"{report_id}.csv")
            df.to_csv(file_path, index=False)

            return file_path
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return ""

    def _export_to_excel(
        self, report_id: str, report_data: Dict[str, Any], include_charts: bool
    ) -> str:
        """Export report to Excel format"""
        try:
            file_path = os.path.join(self.reports_dir, f"{report_id}.xlsx")

            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                # Summary sheet
                summary = report_data.get('summary', {})
                summary_df = pd.DataFrame([summary])
                summary_df.to_excel(writer, sheet_name='Summary', index=False)

                # Transactions sheet (if available)
                transactions = report_data.get('transactions', [])
                if transactions:
                    transactions_df = pd.DataFrame(transactions)
                    transactions_df.to_excel(writer, sheet_name='Transactions', index=False)

                # Category breakdown sheet
                category_breakdown = report_data.get('categoryBreakdown', {})
                if category_breakdown:
                    cat_df = pd.DataFrame([
                        {'Category': k, 'Amount': v}
                        for k, v in category_breakdown.items()
                    ])
                    cat_df.to_excel(writer, sheet_name='Categories', index=False)

            return file_path
        except Exception as e:
            print(f"Error exporting to Excel: {e}")
            return ""

    def _export_to_pdf(
        self, report_id: str, report_data: Dict[str, Any], include_charts: bool
    ) -> str:
        """Export report to PDF format"""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

            file_path = os.path.join(self.reports_dir, f"{report_id}.pdf")

            doc = SimpleDocTemplate(file_path, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []

            # Title
            title = Paragraph("Spending Analytics Report", styles['Title'])
            story.append(title)
            story.append(Spacer(1, 12))

            # Summary
            summary = report_data.get('summary', {})
            summary_data = [
                ['Metric', 'Value'],
                ['Total Spend', f"${summary.get('totalSpend', 0):.2f}"],
                ['Transactions', str(summary.get('transactionCount', 0))],
                ['Average Transaction', f"${summary.get('averageTransaction', 0):.2f}"],
            ]

            if summary.get('topCategory'):
                summary_data.append(['Top Category', summary['topCategory']])
            if summary.get('topMerchant'):
                summary_data.append(['Top Merchant', summary['topMerchant']])

            summary_table = Table(summary_data)
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            story.append(summary_table)
            story.append(Spacer(1, 12))

            # Build PDF
            doc.build(story)

            return file_path
        except Exception as e:
            print(f"Error exporting to PDF: {e}")
            return ""

    def schedule_report(
        self,
        request: ReportRequest,
        email_recipients: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Schedule a recurring report.

        Args:
            request: Report request with schedule frequency
            email_recipients: Optional list of email recipients

        Returns:
            Schedule confirmation with job ID
        """
        # This would integrate with APScheduler
        # For now, return a mock schedule confirmation

        schedule_id = str(uuid.uuid4())

        return {
            'scheduleId': schedule_id,
            'frequency': request.scheduleFrequency.value if request.scheduleFrequency else None,
            'reportType': request.reportType.value,
            'outputFormat': request.outputFormat.value,
            'emailRecipients': email_recipients or [],
            'status': 'scheduled',
            'nextRun': 'TBD'  # Would calculate based on frequency
        }
