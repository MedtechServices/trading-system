from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtGui import QColor
from PySide6.QtCore import Qt
from models.dto import OpenPosition


HEADERS = [
    "Symbol", "Side", "Entry Price", "Quantity",
    "Stop Loss", "Take Profit", "Unrealized PnL",
    "Status", "Last Update (UTC)"
]

COLOR_LONG = QColor("#1a3a5c")
COLOR_SHORT = QColor("#3a1a1a")
COLOR_POS_PNL = QColor("#1a4a1a")
COLOR_NEG_PNL = QColor("#4a1a1a")


def _fmt(val, decimals=4) -> str:
    if val is None:
        return "—"
    try:
        return f"{float(val):,.{decimals}f}"
    except (TypeError, ValueError):
        return str(val)


class TradesTable(QTableWidget):
    def __init__(self, parent=None):
        super().__init__(0, len(HEADERS), parent)
        self.setHorizontalHeaderLabels(HEADERS)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSortingEnabled(True)
        self.verticalHeader().setVisible(False)
        self.setAlternatingRowColors(True)

    def load(self, positions: list[OpenPosition]):
        self.setSortingEnabled(False)
        self.setRowCount(len(positions))
        for row, pos in enumerate(positions):
            pnl = pos.unrealized_pnl
            try:
                pnl_float = float(pnl) if pnl is not None else 0.0
            except (TypeError, ValueError):
                pnl_float = 0.0

            side_upper = (pos.side or "").upper()
            if side_upper == "LONG":
                row_bg = COLOR_LONG
            elif side_upper == "SHORT":
                row_bg = COLOR_SHORT
            else:
                row_bg = None

            pnl_bg = COLOR_POS_PNL if pnl_float >= 0 else COLOR_NEG_PNL

            values = [
                pos.symbol_code,
                pos.side,
                _fmt(pos.entry_price, 4),
                _fmt(pos.quantity, 6),
                _fmt(pos.stop_loss, 4),
                _fmt(pos.take_profit, 4),
                _fmt(pos.unrealized_pnl, 4),
                pos.current_status,
                str(pos.last_update_utc) if pos.last_update_utc else "—",
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if col == 6:
                    item.setBackground(pnl_bg)
                elif row_bg:
                    item.setBackground(row_bg)
                self.setItem(row, col, item)
        self.setSortingEnabled(True)
