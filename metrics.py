import pandas as pd


def compute_metrics(prices, investment, risk_free_rate):
    rf = risk_free_rate / 100
    first = prices.bfill().iloc[0]
    last = prices.iloc[-1]
    n_years = len(prices) / 252
    daily_returns = prices.pct_change().dropna()

    rows = []
    for ticker in prices.columns:
        total_ret = (last[ticker] / first[ticker] - 1) * 100
        cagr = ((last[ticker] / first[ticker]) ** (1 / n_years) - 1) * 100
        vol = daily_returns[ticker].std() * (252 ** 0.5) * 100
        sharpe = (cagr / 100 - rf) / (vol / 100)
        max_dd = (prices[ticker] / prices[ticker].cummax() - 1).min() * 100
        final_val = investment * (last[ticker] / first[ticker])
        gain = final_val - investment

        gain_str = f"+${gain:,.0f}" if gain >= 0 else f"-${abs(gain):,.0f}"

        rows.append({
            "Ticker": ticker,
            "Total Return": f"{total_ret:+.1f}%",
            "Ann. Return (CAGR)": f"{cagr:+.1f}%",
            "Volatility": f"{vol:.1f}%",
            "Sharpe Ratio": f"{sharpe:.2f}",
            "Max Drawdown": f"{max_dd:.1f}%",
            f"Value of ${investment:,.0f}": f"${final_val:,.0f} ({gain_str})",
        })

    return pd.DataFrame(rows).set_index("Ticker")


def best_worst_months(prices):
    monthly = prices.resample("ME").last()
    monthly_returns = monthly.pct_change().dropna() * 100

    rows = []
    for ticker in monthly_returns.columns:
        series = monthly_returns[ticker].dropna()
        best_idx = series.idxmax()
        worst_idx = series.idxmin()
        rows.append({
            "Ticker": ticker,
            "Best Month": best_idx.strftime("%b %Y"),
            "Best Return": f"+{series[best_idx]:.1f}%",
            "Worst Month": worst_idx.strftime("%b %Y"),
            "Worst Return": f"{series[worst_idx]:.1f}%",
        })

    return pd.DataFrame(rows).set_index("Ticker")
