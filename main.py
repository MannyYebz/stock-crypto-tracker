from src.crypto_tracker.fetch_crypto import (
    get_current_prices,
    get_all_history,
    print_price_summary,
)
from src.crypto_tracker.analyze_crypto import (
    plot_current_prices,
    plot_price_history,
    plot_volatility,
    plot_correlation_heatmap,
)


def main():
    print()
    print("  CRYPTO TRACKER")
    print("  ===============")
    print()

    print("  Fetching current prices...")
    current = get_current_prices()
    print_price_summary(current)

    history = get_all_history(30)

    print()
    print("  Generating charts...")
    print()

    plot_current_prices(current)
    plot_price_history(history)
    plot_volatility(history)
    plot_correlation_heatmap(history)

    print()
    print("  Done. Charts saved to /charts")


if __name__ == "__main__":
    main()