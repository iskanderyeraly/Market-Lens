import streamlit as st
from datetime import date
from data import fetch_prices
from charts import (COLORS, normalized_chart, individual_charts,
                    correlation_heatmap, rolling_volatility_chart, drawdown_chart)
from metrics import compute_metrics, best_worst_months
from export import generate_pdf

st.set_page_config(
    page_title="Market Lens",
    page_icon="📈",
    layout="wide"
)

# ── Global styles ─────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif !important;
}

.section-hdr {
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    color: #7788aa !important;
    border-left: 2px solid #00b4ff !important;
    padding-left: 10px !important;
    margin: 20px 0 4px 0 !important;
    display: block;
}

[data-testid="stCaptionContainer"] p {
    color: #445566 !important;
    font-size: 11px !important;
    margin-top: 0 !important;
}

input {
    font-family: 'IBM Plex Mono', monospace !important;
}

.metrics-tbl {
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 8px;
}
.metrics-tbl th {
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: 10px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #445566;
    text-align: right;
    padding: 8px 14px;
    border-bottom: 1px solid #2a2d35;
    white-space: nowrap;
}
.metrics-tbl th:first-child { text-align: left; }
.metrics-tbl td {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 13px;
    text-align: right;
    padding: 10px 14px;
    border-bottom: 1px solid #1a1d23;
    white-space: nowrap;
}
.metrics-tbl td:first-child { text-align: left; }
.metrics-tbl tr:last-child td { border-bottom: none; }
.metrics-tbl tr:hover td { background: #111318; }
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────

def _section(title, caption=None):
    st.markdown(f'<p class="section-hdr">{title}</p>', unsafe_allow_html=True)
    if caption:
        st.caption(caption)


def _metrics_html(prices, investment, risk_free_rate):
    G, A, R = "#00d97e", "#ffd93d", "#ff6b6b"

    def c_ret(v):  return G if v >= 15  else (A if v >= 0   else R)
    def c_cagr(v): return G if v >= 8   else (A if v >= 0   else R)
    def c_vol(v):  return G if v <= 15  else (A if v <= 25  else R)
    def c_shr(v):  return G if v >= 1.0 else (A if v >= 0.5 else R)
    def c_dd(v):   return G if v >= -15 else (A if v >= -30 else R)

    rf    = risk_free_rate / 100
    first = prices.bfill().iloc[0]
    last  = prices.iloc[-1]
    n_yrs = len(prices) / 252
    daily = prices.pct_change().dropna()

    rows = ""
    for i, ticker in enumerate(prices.columns):
        dot  = COLORS[i % len(COLORS)]
        tr   = (last[ticker] / first[ticker] - 1) * 100
        cagr = ((last[ticker] / first[ticker]) ** (1 / n_yrs) - 1) * 100
        vol  = daily[ticker].std() * (252 ** 0.5) * 100
        shr  = (cagr / 100 - rf) / (vol / 100)
        dd   = (prices[ticker] / prices[ticker].cummax() - 1).min() * 100
        fval = investment * (last[ticker] / first[ticker])
        gain = fval - investment
        g_str = f"+${gain:,.0f}" if gain >= 0 else f"-${abs(gain):,.0f}"

        rows += f"""
        <tr>
          <td>
            <span style="color:{dot};font-size:9px;vertical-align:middle;">&#9679;</span>
            &nbsp;<span style="color:#ccd0d9;">{ticker}</span>
          </td>
          <td style="color:{c_ret(tr)}">{tr:+.1f}%</td>
          <td style="color:{c_cagr(cagr)}">{cagr:+.1f}%</td>
          <td style="color:{c_vol(vol)}">{vol:.1f}%</td>
          <td style="color:{c_shr(shr)}">{shr:.2f}</td>
          <td style="color:{c_dd(dd)}">{dd:.1f}%</td>
          <td style="color:{c_ret(gain / investment * 100)}">
            ${fval:,.0f}&nbsp;<span style="color:#445566;font-size:11px;">({g_str})</span>
          </td>
        </tr>"""

    def _ranges(specs):
        parts = "".join(
            f'<span style="color:{color};font-size:9px;font-family:IBM Plex Mono,monospace;">{label}</span>'
            for color, label in specs
        )
        return f'<div style="margin-top:4px;display:flex;gap:6px;justify-content:flex-end;">{parts}</div>'

    hdr_ret  = _ranges([(G, "≥15%"), (A, "0–15%"), (R, "<0%")])
    hdr_cagr = _ranges([(G, "≥8%"),  (A, "0–8%"),  (R, "<0%")])
    hdr_vol  = _ranges([(G, "<15%"), (A, "15–25%"), (R, ">25%")])
    hdr_shr  = _ranges([(G, "≥1.0"), (A, "0.5–1.0"), (R, "<0.5")])
    hdr_dd   = _ranges([(G, ">−15%"), (A, "−15–30%"), (R, "<−30%")])
    hdr_inv  = _ranges([(G, "≥15% gain"), (A, "0–15% gain"), (R, "loss")])

    return f"""
    <div style="overflow-x:auto;">
    <table class="metrics-tbl">
      <thead><tr>
        <th>Ticker</th>
        <th>Total Return{hdr_ret}</th>
        <th>Ann. Return{hdr_cagr}</th>
        <th>Volatility{hdr_vol}</th>
        <th>Sharpe{hdr_shr}</th>
        <th>Max Drawdown{hdr_dd}</th>
        <th>If ${investment:,.0f}{hdr_inv}</th>
      </tr></thead>
      <tbody>{rows}</tbody>
    </table>
    </div>"""


# ── Session state ─────────────────────────────────────────────────────────────

if "ticker_list" not in st.session_state:
    st.session_state.ticker_list = ["VEQT.TO", "VFV.TO", "XIC.TO", "SPY"]

if "pdf_bytes" not in st.session_state:
    st.session_state.pdf_bytes = None

# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.title("Market Lens")
    st.markdown("---")

    st.subheader("Tickers")

    updated_list = []
    remove_idx = None

    for i in range(len(st.session_state.ticker_list)):
        col1, col2 = st.columns([5, 1])
        with col1:
            val = st.text_input(
                "Ticker",
                value=st.session_state.ticker_list[i],
                key=f"ticker_{i}",
                label_visibility="collapsed"
            )
            updated_list.append(val.strip().upper())
        with col2:
            if st.button("✕", key=f"rm_{i}"):
                remove_idx = i

    if remove_idx is not None:
        new_list = [t for j, t in enumerate(updated_list) if j != remove_idx]
        st.session_state.ticker_list = new_list
        for i in range(len(updated_list)):
            st.session_state.pop(f"ticker_{i}", None)
        st.rerun()
    else:
        st.session_state.ticker_list = updated_list

    if len(st.session_state.ticker_list) < 5:
        if st.button("＋ Add Ticker"):
            st.session_state.ticker_list.append("")
            st.rerun()

    tickers = [t for t in st.session_state.ticker_list if t]

    st.markdown("---")
    st.subheader("Date Range")
    end_default   = date.today()
    start_default = end_default.replace(year=end_default.year - 3)

    start_date = st.date_input("Start Date", value=start_default, format="DD/MM/YYYY")
    end_date   = st.date_input("End Date",   value=end_default,   format="DD/MM/YYYY")

    st.markdown("---")
    st.subheader("Investment Calculator")
    investment = st.number_input(
        "If I had invested ($)",
        min_value=100, value=10000, step=500
    )
    risk_free_rate = st.number_input(
        "Risk-Free Rate (%)",
        min_value=0.0, max_value=20.0, value=3.0, step=0.25,
        help="The return you could get with zero risk (e.g. a Government of Canada T-bill). Used to calculate the Sharpe Ratio. Check bankofcanada.ca for the current rate."
    )

# ── Main area ─────────────────────────────────────────────────────────────────

title_col, btn_col = st.columns([6, 1])
with title_col:
    st.title("📈 Market Lens")
    st.caption("Stock & ETF Comparison Dashboard")

if not tickers:
    st.warning("Enter at least one ticker in the sidebar to get started.")
    st.stop()

if start_date >= end_date:
    st.error("Start date must be before end date.")
    st.stop()

with st.spinner("Fetching price data..."):
    prices, failed = fetch_prices(tickers, start_date, end_date)

if failed:
    st.warning(
        f"Could not load data for: **{', '.join(failed)}**. "
        "Please double-check those ticker symbols."
    )

if prices.empty:
    st.error("No data could be loaded. Please check your tickers and date range.")
    st.stop()

spy_ref = None
if "SPY" not in prices.columns:
    spy_data, _ = fetch_prices(["SPY"], start_date, end_date)
    if not spy_data.empty:
        spy_ref = spy_data["SPY"]

# ── View toggle ───────────────────────────────────────────────────────────────

view_mode = st.radio(
    "View", ["Combined", "Individual"],
    horizontal=True, label_visibility="collapsed"
)

st.markdown("---")

if view_mode == "Combined":
    _section("Total Return (%)")
    st.plotly_chart(normalized_chart(prices, spy_ref=spy_ref), use_container_width=True)
else:
    figures = individual_charts(prices)
    pairs = [figures[i:i+2] for i in range(0, len(figures), 2)]
    for pair in pairs:
        cols = st.columns(2)
        for col, fig in zip(cols, pair):
            with col:
                st.plotly_chart(fig, use_container_width=True)

# ── Metrics ───────────────────────────────────────────────────────────────────

st.markdown("---")
_section("Performance Metrics")
st.markdown(_metrics_html(prices, investment, risk_free_rate), unsafe_allow_html=True)

# ── Charts ────────────────────────────────────────────────────────────────────

st.markdown("---")
_section("Rolling 30-Day Volatility",
          "Annualized volatility over a trailing 30-day window. Spikes indicate periods of elevated market stress.")
st.plotly_chart(rolling_volatility_chart(prices), use_container_width=True)

st.markdown("---")
_section("Drawdown from Peak",
          "How far each ticker was below its highest point at any given time. 0% means the ticker was at a new high that day.")
st.plotly_chart(drawdown_chart(prices), use_container_width=True)

st.markdown("---")
_section("Best & Worst Month",
          "The single best and worst calendar month return for each ticker over the selected date range.")
st.dataframe(best_worst_months(prices), use_container_width=True)

if len(prices.columns) > 1:
    st.markdown("---")
    _section("Correlation Matrix",
             "Based on daily returns. Values closer to +1.0 mean the two assets move together; closer to 0 means they move independently.")
    st.plotly_chart(correlation_heatmap(prices), use_container_width=True)

# ── PDF export ────────────────────────────────────────────────────────────────

with btn_col:
    st.markdown("<div style='margin-top:18px;'></div>", unsafe_allow_html=True)
    if st.button("📄 PDF", use_container_width=True):
        with st.spinner("Building PDF — this may take 10–15 seconds..."):
            st.session_state.pdf_bytes = generate_pdf(
                prices, investment, risk_free_rate,
                start_date, end_date, spy_ref=spy_ref
            )
    if st.session_state.pdf_bytes:
        st.download_button(
            label="⬇ Download",
            data=st.session_state.pdf_bytes,
            file_name=f"market_lens_{date.today().strftime('%Y%m%d')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
