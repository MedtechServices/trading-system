from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtGui import QColor
from PySide6.QtCore import Qt
from models.dto import ServiceStatus


HEADERS = [
    "Service", "Status", "Stale", "Last Success (UTC)",
    "Runs Today", "Errors Today", "Rows Written"
]

COLOR_OK = QColor("#2d6a2d")
COLOR_STALE = QColor("#7a6a00")
COLOR_ERROR = QColor("#7a1a1a")
COLOR_OK_FG = QColor("#a8f0a8")
COLOR_STALE_FG = QColor("#ffe87a")
COLOR_ERROR_FG = QColor("#ffaaaa")


def _fmt(val) -> str:
    if val is None:
        return "—"
    return str(val)


class ServiceTable(QTableWidget):
    def __init__(self, parent=None):
        super().__init__(0, len(HEADERS), parent)
        self.setHorizontalHeaderLabels(HEADERS)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSortingEnabled(True)
        self.verticalHeader().setVisible(False)
        self.setAlternatingRowColors(True)

    def load(self, services: list[ServiceStatus]):
        self.setSortingEnabled(False)
        self.setRowCount(len(services))
        for row, svc in enumerate(services):
            values = [
                svc.service_name,
                svc.status,
                "Yes" if svc.is_stale else "No",
                _fmt(svc.last_success_utc),
                str(svc.runs_today),
                str(svc.errors_today),
                str(svc.rows_written_today),
            ]
            if svc.status.upper() != "OK":
                bg, fg = COLOR_ERROR, COLOR_ERROR_FG
            elif svc.is_stale:
                bg, fg = COLOR_STALE, COLOR_STALE_FG
            else:
                bg, fg = COLOR_OK, COLOR_OK_FG

            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item.setBackground(bg)
                item.setForeground(fg)
                self.setItem(row, col, item)
        self.setSortingEnabled(True)
