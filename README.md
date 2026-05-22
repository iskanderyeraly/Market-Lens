# Market Lens

A stock and ETF comparison dashboard built with Python and Streamlit.

**Live app:** [iskanderyeraly-market-lens.streamlit.app](https://iskanderyeraly-market-lens.streamlit.app)

---

## What it does

Compare up to 5 stocks or ETFs side by side using real price data from Yahoo Finance.

- Normalized % return chart with SPY as a reference line
- Performance metrics: Total Return, Annualized Return, Volatility, Sharpe Ratio, Max Drawdown
- "What if I invested $X" calculator with adjustable risk-free rate
- Rolling 30-day volatility chart
- Drawdown from peak chart
- Best and worst month table
- Correlation matrix heatmap
- PDF export of the full report
- Combined and individual ticker views
- Dynamic ticker add/remove (up to 5)

---

## Running locally

**1. Clone the repo**
```
git clone https://github.com/iskanderyeraly/Market-Lens.git
cd Market-Lens
```

**2. Install dependencies**
```
pip install -r requirements.txt
```

**3. Run the app**
```
streamlit run app.py
```

---

## Built with

- [Streamlit](https://streamlit.io) — dashboard framework
- [yfinance](https://github.com/ranaroussi/yfinance) — price data
- [Plotly](https://plotly.com/python/) — interactive charts
- [pandas](https://pandas.pydata.org) — data processing
- [fpdf2](https://py-pdf.github.io/fpdf2/) — PDF export
- [kaleido](https://github.com/plotly/Kaleido) — chart image rendering
