import time
import requests
import psycopg2
from datetime import datetime, UTC

DB_CONFIG = {
    "host": "localhost",
    "database": "trading_engine",
    "user": "postgres",
    "password": "Boa01246952nerg#"
}

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]

BINANCE_URL = "https://fapi.binance.com/fapi/v1/premiumIndex"


def fetch_funding(symbol):
    response = requests.get(BINANCE_URL, params={"symbol": symbol}, timeout=10)
    response.raise_for_status()
    return response.json()


def insert_funding(conn, symbol, data):
    cursor = conn.cursor()

    event_time = datetime.now(UTC).replace(tzinfo=None)
    funding_rate = float(data["lastFundingRate"])
    mark_price = float(data["markPrice"])

    cursor.execute("""
        INSERT INTO market_data.binance_funding_rate_snapshots (
            symbol_code,
            event_time_utc,
            funding_rate,
            mark_price
        )
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (symbol_code, event_time_utc)
        DO NOTHING;
    """, (
        symbol,
        event_time,
        funding_rate,
        mark_price
    ))

    conn.commit()


def run():
    conn = psycopg2.connect(**DB_CONFIG)

    for symbol in SYMBOLS:
        try:
            data = fetch_funding(symbol)
            insert_funding(conn, symbol, data)
            print(f"{symbol} OK")
        except Exception as e:
            print(f"{symbol} ERROR: {e}")

    conn.close()


if __name__ == "__main__":
    while True:
        run()
        time.sleep(300)