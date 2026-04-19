import time
import requests
import psycopg2
from datetime import datetime

DB_CONFIG = {
    "host": "localhost",
    "database": "trading_engine",
    "user": "postgres",
    "password": "Boa01246952nerg#"
}

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]

BINANCE_URL = "https://api.binance.com/api/v3/klines"


def fetch_ohlcv(symbol):
    params = {
        "symbol": symbol,
        "interval": "1m",
        "limit": 2
    }

    response = requests.get(BINANCE_URL, params=params)
    data = response.json()

    return data[-1]  # letzte Candle


def insert_ohlcv(conn, symbol, kline):
    cursor = conn.cursor()

    open_time = datetime.utcfromtimestamp(kline[0] / 1000)
    close_time = datetime.utcfromtimestamp(kline[6] / 1000)

    cursor.execute("""
        INSERT INTO market_data.binance_ohlcv_1m (
            symbol_code,
            timeframe_code,
            open_time_utc,
            close_time_utc,
            open_price,
            high_price,
            low_price,
            close_price,
            volume_base,
            volume_quote,
            trade_count,
            taker_buy_base_volume,
            taker_buy_quote_volume
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (symbol_code, timeframe_code, open_time_utc)
        DO NOTHING;
    """, (
        symbol,
        "1m",
        open_time,
        close_time,
        float(kline[1]),
        float(kline[2]),
        float(kline[3]),
        float(kline[4]),
        float(kline[5]),
        float(kline[7]),
        int(kline[8]),
        float(kline[9]),
        float(kline[10])
    ))

    conn.commit()


def run():
    conn = psycopg2.connect(**DB_CONFIG)

    for symbol in SYMBOLS:
        try:
            kline = fetch_ohlcv(symbol)
            insert_ohlcv(conn, symbol, kline)
            print(f"{symbol} OK")
        except Exception as e:
            print(f"{symbol} ERROR:", e)

    conn.close()


if __name__ == "__main__":
    while True:
        run()
        time.sleep(60)