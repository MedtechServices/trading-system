from dataclasses import dataclass, field
from typing import Any


@dataclass
class ServiceStatus:
    service_name: str = ""
    status: str = ""
    is_stale: bool = False
    last_success_utc: Any = None
    runs_today: int = 0
    errors_today: int = 0
    rows_written_today: int = 0


@dataclass
class SignalDecisionAction:
    symbol: str = ""
    strategy: str = ""
    signal: str = ""
    signal_time: Any = None
    decision: str = ""
    reason: str = ""
    confidence: Any = None
    risk: Any = None
    action_type: str = ""
    action_status: str = ""
    quantity: Any = None
    price: Any = None
    message: str = ""


@dataclass
class OpenPosition:
    symbol_code: str = ""
    side: str = ""
    entry_price: Any = None
    quantity: Any = None
    stop_loss: Any = None
    take_profit: Any = None
    unrealized_pnl: Any = None
    current_status: str = ""
    last_update_utc: Any = None


@dataclass
class ErrorEntry:
    service_name: str = ""
    error_utc: Any = None
    error_type: str = ""
    error_message: str = ""


@dataclass
class MonitorSummary:
    raw: dict = field(default_factory=dict)
