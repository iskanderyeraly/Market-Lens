import plotly.graph_objects as go

COLORS = ["#00ff9f", "#00b4ff", "#ff6b6b", "#ffd93d", "#c77dff"]

COLORS_RGBA = [
    "rgba(0,255,159,0.1)",
    "rgba(0,180,255,0.1)",
    "rgba(255,107,107,0.1)",
    "rgba(255,217,61,0.1)",
    "rgba(199,125,255,0.1)",
]


def normalized_chart(prices, spy_ref=None):
    returns = (prices / prices.bfill().iloc[0] - 1) * 100

    fig = go.Figure()

    for i, ticker in enumerate(returns.columns):
        color = COLORS[i % len(COLORS)]
        fig.add_trace(go.Scatter(
            x=returns.index,
            y=returns[ticker],
            name=ticker,
            line=dict(color=color, width=2.5),
            hovertemplate="%{y:+.1f}%<extra></extra>"
        ))

    if spy_ref is not None:
        spy_returns = (spy_ref / spy_ref.bfill().iloc[0] - 1) * 100
        fig.add_trace(go.Scatter(
            x=spy_returns.index,
            y=spy_returns,
            name="SPY (ref)",
            line=dict(color="#555566", width=1.5, dash="dot"),
            opacity=0.6,
            hovertemplate="%{y:+.1f}%<extra></extra>"
        ))

    fig.update_layout(
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
        font=dict(color="#ffffff", family="IBM Plex Mono, monospace"),
        xaxis=dict(
            gridcolor="#1f2330",
            showline=False,
            zeroline=False
        ),
        yaxis=dict(
            gridcolor="#1f2330",
            showline=False,
            zeroline=True,
            zerolinecolor="#333344",
            zerolinewidth=1,
            tickformat="+.0f",
            ticksuffix="%"
        ),
        legend=dict(
            bgcolor="#1a1d23",
            bordercolor="#2a2d35",
            borderwidth=1,
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5
        ),
        hovermode="x unified",
        margin=dict(l=20, r=20, t=60, b=20),
        height=500
    )

    return fig


def individual_charts(prices):
    figures = []

    for i, ticker in enumerate(prices.columns):
        color = COLORS[i % len(COLORS)]
        fill_color = COLORS_RGBA[i % len(COLORS_RGBA)]

        returns = (prices[ticker] / prices[ticker].bfill().iloc[0] - 1) * 100

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=returns.index,
            y=returns,
            name=ticker,
            line=dict(color=color, width=2),
            fill="tozeroy",
            fillcolor=fill_color,
            hovertemplate="%{y:+.1f}%<extra></extra>"
        ))

        fig.update_layout(
            plot_bgcolor="#0e1117",
            paper_bgcolor="#0e1117",
            font=dict(color="#ffffff", family="IBM Plex Mono, monospace"),
            title=dict(text=ticker, font=dict(size=15, color=color, family="IBM Plex Mono, monospace")),
            xaxis=dict(gridcolor="#1f2330", showline=False, zeroline=False),
            yaxis=dict(
                gridcolor="#1f2330",
                showline=False,
                zeroline=True,
                zerolinecolor="#333344",
                zerolinewidth=1,
                tickformat="+.0f",
                ticksuffix="%"
            ),
            hovermode="x",
            margin=dict(l=20, r=20, t=40, b=20),
            height=300,
            showlegend=False
        )

        figures.append(fig)

    return figures


def rolling_volatility_chart(prices):
    roll_vol = prices.pct_change().rolling(30).std() * (252 ** 0.5) * 100

    fig = go.Figure()

    for i, ticker in enumerate(roll_vol.columns):
        color = COLORS[i % len(COLORS)]
        fig.add_trace(go.Scatter(
            x=roll_vol.index,
            y=roll_vol[ticker],
            name=ticker,
            line=dict(color=color, width=2),
            hovertemplate="%{y:.1f}%<extra></extra>"
        ))

    fig.update_layout(
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
        font=dict(color="#ffffff", family="IBM Plex Mono, monospace"),
        xaxis=dict(gridcolor="#1f2330", showline=False, zeroline=False),
        yaxis=dict(
            gridcolor="#1f2330",
            showline=False,
            zeroline=False,
            ticksuffix="%"
        ),
        legend=dict(
            bgcolor="#1a1d23",
            bordercolor="#2a2d35",
            borderwidth=1,
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5
        ),
        hovermode="x unified",
        margin=dict(l=20, r=20, t=40, b=20),
        height=350
    )

    return fig


def drawdown_chart(prices):
    drawdowns = (prices / prices.cummax() - 1) * 100

    fig = go.Figure()

    for i, ticker in enumerate(drawdowns.columns):
        color = COLORS[i % len(COLORS)]
        fill_color = COLORS_RGBA[i % len(COLORS_RGBA)]
        fig.add_trace(go.Scatter(
            x=drawdowns.index,
            y=drawdowns[ticker],
            name=ticker,
            line=dict(color=color, width=2),
            fill="tozeroy",
            fillcolor=fill_color,
            hovertemplate="%{y:.1f}%<extra></extra>"
        ))

    fig.update_layout(
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
        font=dict(color="#ffffff", family="IBM Plex Mono, monospace"),
        xaxis=dict(gridcolor="#1f2330", showline=False, zeroline=False),
        yaxis=dict(
            gridcolor="#1f2330",
            showline=False,
            zeroline=True,
            zerolinecolor="#333344",
            zerolinewidth=1,
            tickformat=".0f",
            ticksuffix="%"
        ),
        legend=dict(
            bgcolor="#1a1d23",
            bordercolor="#2a2d35",
            borderwidth=1,
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5
        ),
        hovermode="x unified",
        margin=dict(l=20, r=20, t=40, b=20),
        height=350
    )

    return fig


def correlation_heatmap(prices):
    corr = prices.pct_change().dropna().corr()

    tickers = corr.columns.tolist()
    values = corr.values.tolist()

    text = [[f"{v:.2f}" for v in row] for row in values]

    colorscale = [
        [0.0,  "#ff6b6b"],
        [0.5,  "#1a1d23"],
        [1.0,  "#00ff9f"],
    ]

    fig = go.Figure(go.Heatmap(
        z=values,
        x=tickers,
        y=tickers,
        text=text,
        texttemplate="%{text}",
        textfont=dict(size=14, color="#ffffff", family="IBM Plex Mono, monospace"),
        colorscale=colorscale,
        zmin=-1,
        zmax=1,
        showscale=True,
        colorbar=dict(
            tickvals=[-1, -0.5, 0, 0.5, 1],
            ticktext=["-1.0", "-0.5", "0.0", "+0.5", "+1.0"],
            tickfont=dict(color="#ffffff"),
            outlinewidth=0,
        )
    ))

    fig.update_layout(
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
        font=dict(color="#ffffff", family="IBM Plex Mono, monospace"),
        xaxis=dict(showgrid=False, side="bottom"),
        yaxis=dict(showgrid=False, autorange="reversed"),
        margin=dict(l=20, r=20, t=20, b=20),
        height=400,
    )

    return fig
