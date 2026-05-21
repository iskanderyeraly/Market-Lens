import io
from datetime import date as date_type

from fpdf import FPDF

from charts import normalized_chart, rolling_volatility_chart, drawdown_chart, correlation_heatmap
from metrics import compute_metrics, best_worst_months

PAGE_W = 190
MARGIN = 10
DARK = (20, 20, 30)
LIGHT_GREY = (240, 240, 245)


def _fig_png(fig, width=1400, height=520):
    return io.BytesIO(fig.to_image(format="png", width=width, height=height, scale=1))


def _section_header(pdf, title):
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(*DARK)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(PAGE_W, 7, f"  {title}", ln=True, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)


def _add_chart(pdf, fig, h=78):
    if pdf.get_y() + h + 10 > pdf.page_break_trigger:
        pdf.add_page()
    pdf.image(_fig_png(fig), x=MARGIN, w=PAGE_W, h=h)
    pdf.ln(4)


def _add_table(pdf, df, col_widths, headers=None):
    if headers is None:
        headers = ["Ticker"] + list(df.columns)

    # Header row
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_fill_color(*LIGHT_GREY)
    for header, w in zip(headers, col_widths):
        pdf.cell(w, 6.5, header, border=1, align="C", fill=True)
    pdf.ln()

    # Data rows
    for ticker, row in df.iterrows():
        if pdf.get_y() + 7 > pdf.page_break_trigger:
            pdf.add_page()
        pdf.set_font("Helvetica", "B", 6.5)
        pdf.cell(col_widths[0], 6.5, str(ticker), border=1, align="C")
        pdf.set_font("Helvetica", "", 6.5)
        for val, w in zip(row, col_widths[1:]):
            pdf.cell(w, 6.5, str(val), border=1, align="C")
        pdf.ln()

    pdf.ln(4)


def generate_pdf(prices, investment, risk_free_rate, start_date, end_date, spy_ref=None):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(MARGIN, 10, MARGIN)
    pdf.add_page()

    # ── Header ────────────────────────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 12, "Market Lens - Performance Report", ln=True, align="C")

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(90, 90, 90)
    pdf.cell(0, 6, "  |  ".join(prices.columns.tolist()), ln=True, align="C")
    pdf.cell(0, 6,
             f"{start_date.strftime('%B %d, %Y')}  to  {end_date.strftime('%B %d, %Y')}",
             ln=True, align="C")
    pdf.cell(0, 6,
             f"Generated on {date_type.today().strftime('%B %d, %Y')}",
             ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)

    # ── Total Return chart ────────────────────────────────────────────────────
    _section_header(pdf, "Total Return (%)")
    _add_chart(pdf, normalized_chart(prices, spy_ref=spy_ref), h=80)

    # ── Performance Metrics table ─────────────────────────────────────────────
    _section_header(pdf, "Performance Metrics")
    metrics_df = compute_metrics(prices, investment, risk_free_rate)
    metrics_headers = ["Ticker", "Total Ret.", "Ann. Ret. (CAGR)",
                       "Volatility", "Sharpe Ratio", "Max Drawdown",
                       f"If ${investment:,.0f} invested"]
    metrics_widths = [20, 24, 34, 24, 26, 28, 54]
    _add_table(pdf, metrics_df, metrics_widths, metrics_headers)

    # ── Rolling 30-Day Volatility ─────────────────────────────────────────────
    _section_header(pdf, "Rolling 30-Day Volatility")
    _add_chart(pdf, rolling_volatility_chart(prices), h=75)

    # ── Drawdown from Peak ────────────────────────────────────────────────────
    _section_header(pdf, "Drawdown from Peak")
    _add_chart(pdf, drawdown_chart(prices), h=75)

    # ── Best & Worst Month table ──────────────────────────────────────────────
    _section_header(pdf, "Best & Worst Month")
    bw_df = best_worst_months(prices)
    bw_widths = [22, 38, 32, 38, 60]
    _add_table(pdf, bw_df, bw_widths)

    # ── Correlation Matrix ────────────────────────────────────────────────────
    if len(prices.columns) > 1:
        _section_header(pdf, "Correlation Matrix")
        _add_chart(pdf, correlation_heatmap(prices), h=88)

    return bytes(pdf.output())
