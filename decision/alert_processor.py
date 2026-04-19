import time
import json
import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "database": "trading_engine",
    "user": "postgres",
    "password": "Boa01246952nerg#"
}


def get_candidates(conn):
    with conn.cursor() as cur:
        cur.execute("""
            SELECT
                alert_id,
                strategy_code,
                symbol_code,
                timeframe_code,
                signal_code,
                strategy_id,
                strategy_name,
                entry_mode,
                direction_mode,
                strategy_is_active,
                symbol_id,
                exchange,
                market_type,
                base_asset,
                quote_asset,
                symbol_is_active,
                is_trade_enabled,
                is_ohlcv_fresh,
                is_oi_fresh,
                is_funding_fresh,
                funding_bias,
                liquidation_intensity_15m,
                liquidation_bias_15m,
                has_minimum_context,
                context_status
            FROM decision.v_alert_context_candidates
            ORDER BY received_utc ASC, alert_id ASC
        """)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]


def evaluate(candidate):
    reasons = []

    if candidate["strategy_id"] is None:
        reasons.append("Strategie unbekannt")
    elif candidate["strategy_is_active"] is not True:
        reasons.append("Strategie inaktiv")

    if candidate["symbol_id"] is None:
        reasons.append("Symbol unbekannt")
    else:
        if candidate["symbol_is_active"] is not True:
            reasons.append("Symbol inaktiv")
        if candidate["is_trade_enabled"] is not True:
            reasons.append("Symbol nicht trade-enabled")

    if candidate["has_minimum_context"] is not True:
        reasons.append("Kein Minimum-Kontext vorhanden")

    if candidate["context_status"] != "OK":
        reasons.append(f"Kontextstatus nicht OK: {candidate['context_status']}")

    if candidate["is_ohlcv_fresh"] is not True:
        reasons.append("OHLCV nicht frisch")

    if candidate["is_oi_fresh"] is not True:
        reasons.append("Open Interest nicht frisch")

    if candidate["is_funding_fresh"] is not True:
        reasons.append("Funding nicht frisch")

    if reasons:
        return {
            "decision_status": "REJECT",
            "execution_allowed": False,
            "confidence_score": 0.0,
            "risk_score": 100.0,
            "reason": " | ".join(reasons),
        }

    return {
        "decision_status": "ACCEPT",
        "execution_allowed": True,
        "confidence_score": 70.0,
        "risk_score": 30.0,
        "reason": "Version-1-Regeln erfüllt",
    }


def write_decision(conn, candidate, result):
    payload = {
        "strategy_is_active": candidate["strategy_is_active"],
        "symbol_is_active": candidate["symbol_is_active"],
        "is_trade_enabled": candidate["is_trade_enabled"],
        "has_minimum_context": candidate["has_minimum_context"],
        "context_status": candidate["context_status"],
        "is_ohlcv_fresh": candidate["is_ohlcv_fresh"],
        "is_oi_fresh": candidate["is_oi_fresh"],
        "is_funding_fresh": candidate["is_funding_fresh"],
        "funding_bias": candidate["funding_bias"],
        "liquidation_intensity_15m": candidate["liquidation_intensity_15m"],
        "liquidation_bias_15m": candidate["liquidation_bias_15m"],
    }

    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO decision.decision_log (
                alert_id,
                strategy_code,
                symbol_code,
                timeframe_code,
                signal_code,
                decision_status,
                execution_allowed,
                confidence_score,
                risk_score,
                context_status,
                funding_bias,
                liquidation_intensity_15m,
                liquidation_bias_15m,
                reason,
                decision_payload,
                processed_by
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s)
        """, (
            candidate["alert_id"],
            candidate["strategy_code"],
            candidate["symbol_code"],
            candidate["timeframe_code"],
            candidate["signal_code"],
            result["decision_status"],
            result["execution_allowed"],
            result["confidence_score"],
            result["risk_score"],
            candidate["context_status"],
            candidate["funding_bias"],
            candidate["liquidation_intensity_15m"],
            candidate["liquidation_bias_15m"],
            result["reason"],
            json.dumps(payload, ensure_ascii=False),
            "RULE_ENGINE_V1"
        ))

    conn.commit()


def mark_processed(conn, alert_id, note):
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE signals.tv_alerts_raw
            SET
                processed_flag = TRUE,
                processed_utc = CURRENT_TIMESTAMP,
                processing_note = %s
            WHERE alert_id = %s
        """, (note, alert_id))
    conn.commit()


def run_once():
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        candidates = get_candidates(conn)

        for candidate in candidates:
            result = evaluate(candidate)
            write_decision(conn, candidate, result)
            mark_processed(
                conn,
                candidate["alert_id"],
                f"{result['decision_status']} durch RULE_ENGINE_V1"
            )
            print(f"Alert {candidate['alert_id']} -> {result['decision_status']}")
    finally:
        conn.close()


if __name__ == "__main__":
    while True:
        try:
            run_once()
        except Exception as e:
            print("PROCESSOR ERROR:", e)
        time.sleep(10)