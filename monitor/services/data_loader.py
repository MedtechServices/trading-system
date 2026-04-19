import logging
from db.connection import fetch_all, fetch_one
from models.dto import (
    ServiceStatus, SignalDecisionAction, OpenPosition, ErrorEntry, MonitorSummary
)

logger = logging.getLogger(__name__)


def _safe(row: dict, key: str, default=None):
    return row.get(key, default)


def load_service_status() -> list[ServiceStatus]:
    rows = fetch_all("SELECT * FROM ops.v_service_status_monitor")
    result = []
    for r in rows:
        result.append(ServiceStatus(
            service_name=_safe(r, "service_name", ""),
            status=_safe(r, "status", ""),
            is_stale=bool(_safe(r, "is_stale", False)),
            last_success_utc=_safe(r, "last_success_utc"),
            runs_today=int(_safe(r, "runs_today") or 0),
            errors_today=int(_safe(r, "errors_today") or 0),
            rows_written_today=int(_safe(r, "rows_written_today") or 0),
        ))
    return result


def load_last_signal() -> SignalDecisionAction | None:
    row = fetch_one("SELECT * FROM ops.v_last_signal_decision_action LIMIT 1")
    if not row:
        return None
    return SignalDecisionAction(
        symbol=_safe(row, "symbol", ""),
        strategy=_safe(row, "strategy", ""),
        signal=_safe(row, "signal", ""),
        signal_time=_safe(row, "signal_time"),
        decision=_safe(row, "decision", ""),
        reason=_safe(row, "reason", ""),
        confidence=_safe(row, "confidence"),
        risk=_safe(row, "risk"),
        action_type=_safe(row, "action_type", ""),
        action_status=_safe(row, "action_status", ""),
        quantity=_safe(row, "quantity"),
        price=_safe(row, "price"),
        message=_safe(row, "message", ""),
    )


def load_recent_signals() -> list[dict]:
    return fetch_all("SELECT * FROM ops.v_recent_signal_decision_action")


def load_positions() -> list[OpenPosition]:
    rows = fetch_all("SELECT * FROM ops.v_open_positions_monitor")
    result = []
    for r in rows:
        result.append(OpenPosition(
            symbol_code=_safe(r, "symbol_code", ""),
            side=_safe(r, "side", ""),
            entry_price=_safe(r, "entry_price"),
            quantity=_safe(r, "quantity"),
            stop_loss=_safe(r, "stop_loss"),
            take_profit=_safe(r, "take_profit"),
            unrealized_pnl=_safe(r, "unrealized_pnl"),
            current_status=_safe(r, "current_status", ""),
            last_update_utc=_safe(r, "last_update_utc"),
        ))
    return result


def load_errors() -> list[ErrorEntry]:
    rows = fetch_all("SELECT * FROM ops.v_recent_errors LIMIT 10")
    result = []
    for r in rows:
        result.append(ErrorEntry(
            service_name=_safe(r, "service_name", ""),
            error_utc=_safe(r, "error_utc"),
            error_type=_safe(r, "error_type", ""),
            error_message=_safe(r, "error_message", ""),
        ))
    return result


def load_summary() -> MonitorSummary:
    row = fetch_one("SELECT * FROM ops.v_monitor_summary LIMIT 1")
    return MonitorSummary(raw=row or {})


def load_decision_stats() -> list[dict]:
    return fetch_all("SELECT * FROM ops.v_decision_stats_today")
