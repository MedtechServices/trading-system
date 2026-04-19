from fastapi import FastAPI, Request
import psycopg2
import json

app = FastAPI()

conn = psycopg2.connect(
    host="localhost",
    database="trading_engine",
    user="postgres",
    password="Boa01246952nerg#"
)

@app.post("/webhook/tradingview")
async def receive_webhook(request: Request):
    payload = await request.json()

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO signals.tv_alerts_raw (
            raw_payload,
            content_type,
            webhook_path,
            remote_addr,
            strategy_code,
            symbol_code,
            timeframe_code,
            signal_code
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        json.dumps(payload),
        "application/json",
        "/webhook/tradingview",
        request.client.host,
        payload.get("strategy"),
        payload.get("symbol"),
        payload.get("timeframe"),
        payload.get("signal")
    ))

    conn.commit()

    return {"status": "ok"}