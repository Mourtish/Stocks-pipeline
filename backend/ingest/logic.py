def percent_change(open_price: float, close_price: float) -> float:
    if open_price == 0:
        raise ValueError("open_price must not be zero")

    return (close_price - open_price) / open_price * 100


def top_mover(bars: list[dict], watchlist: list[str]) -> dict | None:
    watchlist_symbols = set(watchlist)
    best_mover = None
    best_change = -1.0

    for bar in bars:
        ticker = bar.get("T")
        if ticker not in watchlist_symbols:
            continue

        try:
            change = percent_change(bar["o"], bar["c"])
            close = bar["c"]
        except (KeyError, ValueError):
            continue

        if abs(change) > best_change:
            best_mover = {
                "ticker": ticker,
                "percent_change": change,
                "close": close,
            }
            best_change = abs(change)

    return best_mover


if __name__ == "__main__":
    sample = [
        {"T": "AAPL", "o": 100, "c": 103},
        {"T": "MSFT", "o": 0, "c": 50},
        {"T": "NVDA", "c": 50},
        {"T": "TSLA", "o": 200, "c": 190},
    ]
    print(top_mover(sample, ["AAPL", "MSFT", "NVDA", "TSLA"]))
    print(top_mover([], ["AAPL"]))