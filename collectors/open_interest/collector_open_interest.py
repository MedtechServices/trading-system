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

BINANCE_URL = "https://fapi.binance.com/fapi/v1/openInterest"


def fetch_open_interest(symbol):
    response = requests.get(BINANCE_URL, params={"symbol": symbol}, timeout=10)
    response.raise_for_status()
    return response.json()


def insert_open_interest(conn, symbol, data):
    cursor = conn.cursor()

    event_time = datetime.now(UTC).replace(tzinfo=None)
    open_interest = float(data["openInterest"])

    cursor.execute("""
        INSERT INTO market_data.binance_open_interest_snapshots (
            symbol_code,
            event_time_utc,
            open_interest
        )
        VALUES (%s, %s, %s)
        ON CONFLICT (symbol_code, event_time_utc)
        DO NOTHING;
    """, (
        symbol,
        event_time,
        open_interest
    ))

    conn.commit()


def run():
    conn = psycopg2.connect(**DB_CONFIG)

    for symbol in SYMBOLS:
        try:
            data = fetch_open_interest(symbol)
            insert_open_interest(conn, symbol, data)
            print(f"{symbol} OK")
        except Exception as e:
            print(f"{symbol} ERROR: {e}")

    conn.close()


if __name__ == "__main__":
    while True:
        run()
        time.sleep(60)