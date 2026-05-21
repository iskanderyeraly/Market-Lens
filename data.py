import yfinance as yf
import pandas as pd


def fetch_prices(tickers, start_date, end_date):
    valid_data = {}
    failed_tickers = []

    for ticker in tickers:
        try:
            raw = yf.download(ticker, start=start_date, end=end_date,
                              progress=False, auto_adjust=True)

            if raw.empty:
                failed_tickers.append(ticker)
                continue

            close = raw["Close"]
            if isinstance(close, pd.DataFrame):
                close = close.squeeze()

            valid_data[ticker] = close

        except Exception:
            failed_tickers.append(ticker)

    if not valid_data:
        return pd.DataFrame(), failed_tickers

    prices = pd.DataFrame(valid_data)
    prices = prices.dropna(how="all")
    prices = prices.ffill().bfill()

    return prices, failed_tickers
