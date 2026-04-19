from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtGui import QColor
from PySide6.QtCore import Qt
from models.dto import ErrorEntry


HEADERS = ["Service", "Time (UTC)", "Error Type", "Message"]
COLOR_ROW = QColor("#3a1515")
COLOR_FG = QColor("#ffbbbb")


class ErrorPanel(QTableWidget):
    def __init__(self, parent=None):
        super().__init__(0, len(HEADERS), parent)
        self.setHorizontalHeaderLabels(HEADERS)
        hh = self.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.verticalHeader().setVisible(False)

    def load(self, errors: list[ErrorEntry]):
        self.setRowCount(len(errors))
        for row, err in enumerate(errors):
            values = [
                err.service_name,
                str(err.error_utc) if err.error_utc else "—",
                err.error_type,
                err.error_message,
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val or "—")
                item.setBackground(COLOR_ROW)
                item.setForeground(COLOR_FG)
                if col == 3:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                else:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.setItem(row, col, item)
