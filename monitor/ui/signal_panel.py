from PySide6.QtWidgets import QWidget, QGridLayout, QLabel, QFrame
from PySide6.QtGui import QColor, QPalette
from PySide6.QtCore import Qt
from models.dto import SignalDecisionAction


def _fmt(val) -> str:
    if val is None:
        return "—"
    try:
        f = float(val)
        return f"{f:.4f}"
    except (TypeError, ValueError):
        return str(val)


class _Field(QWidget):
    def __init__(self, label: str, parent=None):
        super().__init__(parent)
        layout = QGridLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        self._lbl = QLabel(label + ":")
        self._lbl.setStyleSheet("color: #888; font-size: 11px;")
        self._val = QLabel("—")
        self._val.setStyleSheet("font-weight: bold; font-size: 13px;")
        self._val.setWordWrap(True)
        layout.addWidget(self._lbl, 0, 0)
        layout.addWidget(self._val, 1, 0)

    def set_value(self, text: str, color: str = "#e0e0e0"):
        self._val.setText(text)
        self._val.setStyleSheet(f"font-weight: bold; font-size: 13px; color: {color};")


class SignalPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QGridLayout(self)
        layout.setSpacing(12)

        self.f_symbol = _Field("Symbol")
        self.f_strategy = _Field("Strategy")
        self.f_signal = _Field("Signal")
        self.f_time = _Field("Time")
        self.f_decision = _Field("Decision")
        self.f_reason = _Field("Reason")
        self.f_confidence = _Field("Confidence")
        self.f_risk = _Field("Risk")

        layout.addWidget(self.f_symbol, 0, 0)
        layout.addWidget(self.f_strategy, 0, 1)
        layout.addWidget(self.f_signal, 0, 2)
        layout.addWidget(self.f_time, 0, 3)
        layout.addWidget(self.f_decision, 1, 0)
        layout.addWidget(self.f_confidence, 1, 1)
        layout.addWidget(self.f_risk, 1, 2)
        layout.addWidget(self.f_reason, 1, 3)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep, 2, 0, 1, 4)

        self.f_action_type = _Field("Action Type")
        self.f_action_status = _Field("Action Status")
        self.f_quantity = _Field("Quantity")
        self.f_price = _Field("Price")
        self.f_message = _Field("Message")

        layout.addWidget(self.f_action_type, 3, 0)
        layout.addWidget(self.f_action_status, 3, 1)
        layout.addWidget(self.f_quantity, 3, 2)
        layout.addWidget(self.f_price, 3, 3)
        layout.addWidget(self.f_message, 4, 0, 1, 4)

    def load(self, sda: SignalDecisionAction | None):
        if sda is None:
            for f in [self.f_symbol, self.f_strategy, self.f_signal, self.f_time,
                      self.f_decision, self.f_reason, self.f_confidence, self.f_risk,
                      self.f_action_type, self.f_action_status, self.f_quantity,
                      self.f_price, self.f_message]:
                f.set_value("—")
            return

        self.f_symbol.set_value(sda.symbol or "—", "#7ec8e3")
        self.f_strategy.set_value(sda.strategy or "—")
        self.f_signal.set_value(sda.signal or "—", "#ffe87a")
        self.f_time.set_value(str(sda.signal_time) if sda.signal_time else "—", "#aaa")

        decision = (sda.decision or "").upper()
        dec_color = "#a8f0a8" if decision == "ACCEPT" else "#ffaaaa" if decision == "REJECT" else "#e0e0e0"
        self.f_decision.set_value(decision or "—", dec_color)
        self.f_reason.set_value(sda.reason or "—", "#ccc")
        self.f_confidence.set_value(_fmt(sda.confidence))
        self.f_risk.set_value(_fmt(sda.risk))

        self.f_action_type.set_value(sda.action_type or "—", "#7ec8e3")
        status = (sda.action_status or "").upper()
        st_color = "#a8f0a8" if "OK" in status or "FILL" in status else "#ffaaaa" if "ERR" in status or "FAIL" in status else "#e0e0e0"
        self.f_action_status.set_value(status or "—", st_color)
        self.f_quantity.set_value(_fmt(sda.quantity))
        self.f_price.set_value(_fmt(sda.price))
        self.f_message.set_value(sda.message or "—", "#bbb")
