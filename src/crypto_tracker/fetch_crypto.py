import requests
import pandas as pd
import time
from .utils import format_price, format_large_number


BASE_URL = "https://api.coingecko.com/api/v3"

# Coins we want to track
COINS = [
    "bitcoin",
    "ethereum",
    "solana",
    "cardano",
    "chainlink",
]


def get_current_prices():
    """
    GET /simple/price

    The simplest CoinGecko endpoint. No auth, no params beyond
    the coin ids and currency. Returns current price, market cap,
    24h volume, and 24h price change for each coin.
    """
    url = f"{BASE_URL}/simple/price"
    params = {
        "ids": ",".join(COINS),
        "vs_currencies": "usd",
        "include_market_cap": "true",
        "include_24hr_vol": "true",
        "include_24hr_change": "true",
    }

    response = requests.get(url, params=params)

    if response.status_code != 200:
        print(f"Error {response.status_code}: {response.text}")
        return None

    data = response.json()

    rows = []
    for coin in COINS:
        if coin not in data:
            continue
        d = data[coin]
        rows.append({
            "coin": coin,
            "price_usd": d.get("usd", 0),
            "market_cap": d.get("usd_market_cap", 0),
            "volume_24h": d.get("usd_24h_vol", 0),
            "change_24h": d.get("usd_24h_change", 0),
        })

    df = pd.DataFrame(rows)
    return df


def get_price_history(coin_id, days=30):
    """
    GET /coins/{id}/market_chart

    Returns price history for a single coin over N days.
    CoinGecko returns a list of [timestamp, price] pairs.
    We convert timestamps from milliseconds to datetime.

    This endpoint teaches you about time series data from APIs.
    The timestamp comes back as Unix time in milliseconds,
    which is a very common API pattern.
    """
    url = f"{BASE_URL}/coins/{coin_id}/market_chart"
    params = {
        "vs_currency": "usd",
        "days": days,
        "interval": "daily",
    }

    response = requests.get(url, params=params)

    if response.status_code != 200:
        print(f"  Error fetching {coin_id}: {response.status_code}")
        return None

    data = response.json()

    prices = data.get("prices", [])
    volumes = data.get("total_volumes", [])

    df = pd.DataFrame(prices, columns=["timestamp", "price"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df["coin"] = coin_id

    if volumes:
        vol_df = pd.DataFrame(volumes, columns=["timestamp", "volume"])
        vol_df["timestamp"] = pd.to_datetime(vol_df["timestamp"], unit="ms")
        df = df.merge(vol_df, on="timestamp", how="left")

    return df


def get_all_history(days=30):
    """
    Fetch price history for all coins.
    We sleep 1 second between calls to respect CoinGecko's
    rate limit of 10-30 calls per minute on the free tier.
    Rate limiting is something every API enforces differently.
    """
    print(f"  Fetching {days}-day history for {len(COINS)} coins...")

    all_data = []
    for coin in COINS:
        df = get_price_history(coin, days)
        if df is not None:
            all_data.append(df)
            print(f"  {coin:<12} {len(df)} data points")
        time.sleep(1)

    if not all_data:
        return None

    return pd.concat(all_data, ignore_index=True)


def print_price_summary(df):
    print()
    print("=" * 62)
    print("  CURRENT CRYPTO PRICES")
    print("=" * 62)
    print(f"  {'Coin':<12} {'Price':>12} {'24h Change':>12} {'Market Cap':>14}")
    print("  " + "-" * 58)

    for _, row in df.iterrows():
        change = row["change_24h"]
        change_str = f"+{change:.2f}%" if change >= 0 else f"{change:.2f}%"

        from .utils import format_price, format_large_number
        print(
            f"  {row['coin']:<12} "
            f"{format_price(row['price_usd']):>12} "
            f"{change_str:>12} "
            f"{format_large_number(row['market_cap']):>14}"
        )
    print()


if __name__ == "__main__":
    print()
    print("  CRYPTO DATA PIPELINE")
    print("  =====================")
    print()
    print("  Fetching current prices...")
    current = get_current_prices()
    print_price_summary(current)

    history = get_all_history(30)
    print(f"\n  Total history rows: {len(history)}")