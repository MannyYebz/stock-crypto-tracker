import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
from .utils import (
    set_dark_theme, save_chart, clean_axes,
    ACCENT, GREEN, RED, TEAL, YELLOW, GRAY, COLORS, FIG_SIZE, DARK_BG
)

set_dark_theme()


def plot_current_prices(df):
    if df is None or df.empty:
        print("  No price data.")
        return

    fig, ax = plt.subplots(figsize=FIG_SIZE)
    fig.patch.set_facecolor(DARK_BG)

    colors = [GREEN if x >= 0 else RED for x in df["change_24h"]]
    bars = ax.bar(
        df["coin"],
        df["change_24h"],
        color=colors,
        edgecolor="none",
        width=0.5,
    )

    for bar in bars:
        height = bar.get_height()
        label = f"+{height:.2f}%" if height >= 0 else f"{height:.2f}%"
        va = "bottom" if height >= 0 else "top"
        offset = 0.05 if height >= 0 else -0.05
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + offset,
            label,
            ha="center", va=va,
            fontsize=9, color=GRAY,
        )

    ax.axhline(0, color="#444444", linewidth=1)
    ax.set_ylabel("24h Change (%)", fontsize=10)
    ax.set_title("24-Hour Price Change by Coin",
                 fontsize=14, fontweight="bold", color=ACCENT, pad=15)
    clean_axes(ax)
    ax.yaxis.grid(True)

    save_chart("price_change_24h.png")


def plot_price_history(df):
    if df is None or df.empty:
        print("  No history data.")
        return

    fig, ax = plt.subplots(figsize=FIG_SIZE)
    fig.patch.set_facecolor(DARK_BG)

    coins = df["coin"].unique()
    for i, coin in enumerate(coins):
        coin_df = df[df["coin"] == coin].copy()
        coin_df = coin_df.sort_values("timestamp")

        # Normalize to 100 so all coins are on the same scale
        base = coin_df["price"].iloc[0]
        coin_df["normalized"] = (coin_df["price"] / base) * 100

        ax.plot(
            coin_df["timestamp"],
            coin_df["normalized"],
            color=COLORS[i % len(COLORS)],
            linewidth=1.5,
            label=coin.title(),
        )

    ax.axhline(100, color="#444444", linewidth=1, linestyle="--")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
    plt.xticks(rotation=25, ha="right", fontsize=8)
    ax.set_ylabel("Normalized Price (Base = 100)", fontsize=10)
    ax.set_title("30-Day Price Performance (Normalized)",
                 fontsize=14, fontweight="bold", color=ACCENT, pad=15)
    ax.legend(fontsize=9, loc="upper left", framealpha=0.1)
    clean_axes(ax)
    ax.yaxis.grid(True)

    save_chart("price_history.png")


def plot_volatility(df):
    if df is None or df.empty:
        print("  No history data.")
        return

    volatilities = []
    for coin in df["coin"].unique():
        coin_df = df[df["coin"] == coin].copy().sort_values("timestamp")
        coin_df["daily_return"] = coin_df["price"].pct_change()
        vol = coin_df["daily_return"].std() * 100
        volatilities.append({"coin": coin, "volatility": round(vol, 2)})

    vol_df = pd.DataFrame(volatilities).sort_values("volatility", ascending=True)

    n = len(vol_df)
    fig, ax = plt.subplots(figsize=(10, max(4, n * 0.6)))
    fig.patch.set_facecolor(DARK_BG)

    colors = [RED if v > vol_df["volatility"].mean() else GREEN
              for v in vol_df["volatility"]]

    bars = ax.barh(
        vol_df["coin"],
        vol_df["volatility"],
        color=colors,
        edgecolor="none",
        height=0.4,
    )

    for bar in bars:
        width = bar.get_width()
        ax.text(
            width + 0.05,
            bar.get_y() + bar.get_height() / 2,
            f"{width:.2f}%",
            va="center", fontsize=9, color=GRAY,
        )

    ax.set_title("30-Day Daily Volatility by Coin",
                 fontsize=14, fontweight="bold", color=ACCENT, pad=15)
    clean_axes(ax)
    ax.spines["bottom"].set_visible(False)
    ax.xaxis.set_visible(False)
    ax.tick_params(axis="y", labelsize=10)

    save_chart("volatility.png")


def plot_correlation_heatmap(df):
    if df is None or df.empty:
        print("  No history data.")
        return

    pivot = df.pivot_table(index="timestamp", columns="coin", values="price")
    returns = pivot.pct_change().dropna()
    corr = returns.corr()

    fig, ax = plt.subplots(figsize=(8, 6))
    fig.patch.set_facecolor(DARK_BG)

    im = ax.imshow(corr.values, cmap="RdYlGn", vmin=-1, vmax=1, aspect="auto")

    ax.set_xticks(range(len(corr.columns)))
    ax.set_xticklabels([c.title() for c in corr.columns],
                       rotation=30, ha="right", fontsize=9)
    ax.set_yticks(range(len(corr.index)))
    ax.set_yticklabels([c.title() for c in corr.index], fontsize=9)

    for i in range(len(corr.index)):
        for j in range(len(corr.columns)):
            val = corr.values[i][j]
            ax.text(j, i, f"{val:.2f}",
                    ha="center", va="center",
                    fontsize=9,
                    color="black" if abs(val) > 0.5 else "white")

    plt.colorbar(im, ax=ax, label="Correlation")
    ax.set_title("Price Correlation Between Coins",
                 fontsize=14, fontweight="bold", color=ACCENT, pad=15)

    save_chart("correlation_heatmap.png")