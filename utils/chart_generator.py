import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Any, Optional
import pandas as pd
from io import BytesIO
import base64


class ChartGenerator:
    """
    Generates interactive and static charts for analytics reports.
    Uses Plotly for visualizations.
    """

    def __init__(self, theme: str = "plotly"):
        """
        Initialize ChartGenerator.

        Args:
            theme: Plotly theme ("plotly", "plotly_white", "plotly_dark", etc.)
        """
        self.theme = theme

    def create_time_series_chart(
        self,
        data: List[Dict[str, Any]],
        title: str = "Spending Over Time",
        x_label: str = "Date",
        y_label: str = "Amount ($)"
    ) -> go.Figure:
        """
        Create a time series line chart.

        Args:
            data: List of dicts with 'date' and 'amount' keys
            title: Chart title
            x_label: X-axis label
            y_label: Y-axis label

        Returns:
            Plotly Figure object
        """
        df = pd.DataFrame(data)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['amount'],
            mode='lines+markers',
            name='Spending',
            line=dict(color='#FF6B35', width=3),
            marker=dict(size=8)
        ))

        fig.update_layout(
            title=title,
            xaxis_title=x_label,
            yaxis_title=y_label,
            template=self.theme,
            hovermode='x unified'
        )

        return fig

    def create_category_breakdown_chart(
        self,
        data: Dict[str, Dict[str, float]],
        chart_type: str = "pie",
        title: str = "Spending by Category"
    ) -> go.Figure:
        """
        Create a pie or bar chart for category breakdown.

        Args:
            data: Dict of category -> {amount, count, percent}
            chart_type: "pie" or "bar"
            title: Chart title

        Returns:
            Plotly Figure object
        """
        categories = list(data.keys())
        amounts = [data[cat]['amount'] for cat in categories]

        if chart_type == "pie":
            fig = go.Figure(data=[go.Pie(
                labels=categories,
                values=amounts,
                hole=0.3,
                textinfo='label+percent',
                marker=dict(colors=px.colors.qualitative.Set3)
            )])
        else:  # bar chart
            fig = go.Figure(data=[go.Bar(
                x=categories,
                y=amounts,
                marker=dict(color=px.colors.qualitative.Set3)
            )])
            fig.update_layout(
                xaxis_title="Category",
                yaxis_title="Amount ($)"
            )

        fig.update_layout(
            title=title,
            template=self.theme
        )

        return fig

    def create_merchant_chart(
        self,
        data: Dict[str, Dict[str, Any]],
        top_n: int = 10,
        title: str = "Top Merchants by Spending"
    ) -> go.Figure:
        """
        Create a horizontal bar chart for top merchants.

        Args:
            data: Dict of merchant -> {totalSpend, transactionCount, ...}
            top_n: Number of top merchants to show
            title: Chart title

        Returns:
            Plotly Figure object
        """
        # Sort by total spend and take top N
        sorted_merchants = sorted(
            data.items(),
            key=lambda x: x[1]['totalSpend'],
            reverse=True
        )[:top_n]

        merchants = [m[0] for m in sorted_merchants]
        amounts = [m[1]['totalSpend'] for m in sorted_merchants]

        fig = go.Figure(data=[go.Bar(
            x=amounts,
            y=merchants,
            orientation='h',
            marker=dict(color='#4ECDC4')
        )])

        fig.update_layout(
            title=title,
            xaxis_title="Total Spend ($)",
            yaxis_title="Merchant",
            template=self.theme,
            height=max(400, len(merchants) * 40)
        )

        return fig

    def create_comparison_chart(
        self,
        period1_data: Dict[str, float],
        period2_data: Dict[str, float],
        period1_label: str = "Period 1",
        period2_label: str = "Period 2",
        title: str = "Period Comparison"
    ) -> go.Figure:
        """
        Create a grouped bar chart comparing two periods.

        Args:
            period1_data: Dict of category -> amount for period 1
            period2_data: Dict of category -> amount for period 2
            period1_label: Label for period 1
            period2_label: Label for period 2
            title: Chart title

        Returns:
            Plotly Figure object
        """
        categories = list(set(list(period1_data.keys()) + list(period2_data.keys())))

        fig = go.Figure()

        fig.add_trace(go.Bar(
            name=period1_label,
            x=categories,
            y=[period1_data.get(cat, 0) for cat in categories],
            marker=dict(color='#FF6B35')
        ))

        fig.add_trace(go.Bar(
            name=period2_label,
            x=categories,
            y=[period2_data.get(cat, 0) for cat in categories],
            marker=dict(color='#4ECDC4')
        ))

        fig.update_layout(
            title=title,
            xaxis_title="Category",
            yaxis_title="Amount ($)",
            barmode='group',
            template=self.theme
        )

        return fig

    def create_trend_chart(
        self,
        historical_data: List[Dict[str, Any]],
        forecast_data: Optional[List[Dict[str, Any]]] = None,
        title: str = "Spending Trend with Forecast"
    ) -> go.Figure:
        """
        Create a trend chart with optional forecast overlay.

        Args:
            historical_data: Historical data with 'date' and 'amount'
            forecast_data: Forecast data with 'date' and 'amount'
            title: Chart title

        Returns:
            Plotly Figure object
        """
        hist_df = pd.DataFrame(historical_data)

        fig = go.Figure()

        # Historical data
        fig.add_trace(go.Scatter(
            x=hist_df['date'],
            y=hist_df['amount'],
            mode='lines+markers',
            name='Historical',
            line=dict(color='#FF6B35', width=2),
            marker=dict(size=6)
        ))

        # Forecast data
        if forecast_data:
            forecast_df = pd.DataFrame(forecast_data)
            fig.add_trace(go.Scatter(
                x=forecast_df['date'],
                y=forecast_df['amount'],
                mode='lines',
                name='Forecast',
                line=dict(color='#4ECDC4', width=2, dash='dash')
            ))

        fig.update_layout(
            title=title,
            xaxis_title="Date",
            yaxis_title="Amount ($)",
            template=self.theme,
            hovermode='x unified'
        )

        return fig

    def create_heatmap(
        self,
        data: pd.DataFrame,
        x_col: str,
        y_col: str,
        value_col: str,
        title: str = "Spending Heatmap"
    ) -> go.Figure:
        """
        Create a heatmap visualization.

        Args:
            data: DataFrame with data
            x_col: Column for x-axis
            y_col: Column for y-axis
            value_col: Column for values
            title: Chart title

        Returns:
            Plotly Figure object
        """
        pivot_data = data.pivot_table(
            values=value_col,
            index=y_col,
            columns=x_col,
            aggfunc='sum',
            fill_value=0
        )

        fig = go.Figure(data=go.Heatmap(
            z=pivot_data.values,
            x=pivot_data.columns,
            y=pivot_data.index,
            colorscale='YlOrRd',
            text=pivot_data.values,
            texttemplate='$%{text:.2f}',
            textfont={"size": 10}
        ))

        fig.update_layout(
            title=title,
            xaxis_title=x_col,
            yaxis_title=y_col,
            template=self.theme
        )

        return fig

    def to_html(self, fig: go.Figure) -> str:
        """
        Convert Plotly figure to HTML string.

        Args:
            fig: Plotly Figure object

        Returns:
            HTML string
        """
        return fig.to_html(include_plotlyjs='cdn', full_html=False)

    def to_image(self, fig: go.Figure, format: str = "png") -> bytes:
        """
        Convert Plotly figure to image bytes.

        Args:
            fig: Plotly Figure object
            format: Image format ("png", "jpg", "svg", "pdf")

        Returns:
            Image bytes
        """
        return fig.to_image(format=format)

    def to_base64(self, fig: go.Figure, format: str = "png") -> str:
        """
        Convert Plotly figure to base64 encoded string.

        Args:
            fig: Plotly Figure object
            format: Image format

        Returns:
            Base64 encoded string
        """
        img_bytes = self.to_image(fig, format)
        return base64.b64encode(img_bytes).decode()

    def create_multi_chart_dashboard(
        self,
        charts: List[go.Figure],
        layout: str = "grid"
    ) -> go.Figure:
        """
        Combine multiple charts into a dashboard.

        Args:
            charts: List of Plotly Figure objects
            layout: Layout type ("grid", "vertical", "horizontal")

        Returns:
            Combined Plotly Figure object
        """
        from plotly.subplots import make_subplots

        n_charts = len(charts)

        if layout == "grid":
            rows = (n_charts + 1) // 2
            cols = 2
        elif layout == "vertical":
            rows = n_charts
            cols = 1
        else:  # horizontal
            rows = 1
            cols = n_charts

        fig = make_subplots(rows=rows, cols=cols)

        for i, chart in enumerate(charts):
            row = (i // cols) + 1
            col = (i % cols) + 1

            for trace in chart.data:
                fig.add_trace(trace, row=row, col=col)

        fig.update_layout(
            template=self.theme,
            height=400 * rows,
            showlegend=True
        )

        return fig
