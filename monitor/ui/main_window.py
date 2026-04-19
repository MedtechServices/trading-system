import logging
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTabWidget, QStatusBar, QSizePolicy
)
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QFont

from config.config import REFRESH_INTERVAL_MS, APP_TITLE, APP_MIN_WIDTH, APP_MIN_HEIGHT
from services.data_loader import (
    load_service_status, load_last_signal, load_positions, load_errors, load_summary
)
from ui.service_table import ServiceTable
from ui.trades_table import TradesTable
from ui.signal_panel import SignalPanel
from ui.error_panel import ErrorPanel

logger = logging.getLogger(__name__)

DARK_STYLE = """
QMainWindow, QWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
}
QTabWidget::pane {
    border: 1px solid #313244;
    background: #1e1e2e;
}
QTabBar::tab {
    background: #313244;
    color: #cdd6f4;
    padding: 6px 18px;
    border-radius: 4px 4px 0 0;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background: #45475a;
    color: #cba6f7;
    font-weight: bold;
}
QTableWidget {
    background-color: #181825;
    color: #cdd6f4;
    gridline-color: #313244;
    border: none;
    font-size: 12px;
}
QHeaderView::section {
    background-color: #313244;
    color: #89b4fa;
    padding: 4px;
    border: none;
    font-weight: bold;
}
QPushButton {
    background-color: #45475a;
    color: #cdd6f4;
    border: 1px solid #585b70;
    padding: 6px 16px;
    border-radius: 4px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #585b70;
}
QPushButton:pressed {
    background-color: #313244;
}
QStatusBar {
    background: #181825;
    color: #585b70;
    font-size: 11px;
}
QLabel#section_title {
    color: #89b4fa;
    font-size: 14px;
    font-weight: bold;
    padding: 4px 0;
}
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.setMinimumSize(APP_MIN_WIDTH, APP_MIN_HEIGHT)
        self.setStyleSheet(DARK_STYLE)

        self._build_ui()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(REFRESH_INTERVAL_MS)

        self.refresh()

    def _section_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("section_title")
        font = QFont()
        font.setPointSize(11)
        font.setBold(True)
        lbl.setFont(font)
        return lbl

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setSpacing(6)
        root.setContentsMargins(8, 8, 8, 4)

        # Toolbar
        toolbar = QHBoxLayout()
        self._lbl_last_update = QLabel("Last update: —")
        self._lbl_last_update.setStyleSheet("color: #6c7086; font-size: 11px;")
        self._btn_refresh = QPushButton("Refresh Now")
        self._btn_refresh.clicked.connect(self.refresh)
        toolbar.addWidget(self._lbl_last_update)
        toolbar.addStretch()
        toolbar.addWidget(self._btn_refresh)
        root.addLayout(toolbar)

        # Tabs
        tabs = QTabWidget()
        root.addWidget(tabs)

        # Tab 1: System Status
        tab_status = QWidget()
        vl = QVBoxLayout(tab_status)
        vl.addWidget(self._section_label("System Service Status"))
        self.service_table = ServiceTable()
        vl.addWidget(self.service_table)
        tabs.addTab(tab_status, "System Status")

        # Tab 2: Signal & Decision
        tab_signal = QWidget()
        vl2 = QVBoxLayout(tab_signal)
        vl2.addWidget(self._section_label("Last Signal · Decision · Action"))
        self.signal_panel = SignalPanel()
        vl2.addWidget(self.signal_panel)
        vl2.addStretch()
        tabs.addTab(tab_signal, "Signal / Decision")

        # Tab 3: Open Positions
        tab_trades = QWidget()
        vl3 = QVBoxLayout(tab_trades)
        vl3.addWidget(self._section_label("Open Positions"))
        self.trades_table = TradesTable()
        vl3.addWidget(self.trades_table)
        tabs.addTab(tab_trades, "Open Positions")

        # Tab 4: Errors
        tab_errors = QWidget()
        vl4 = QVBoxLayout(tab_errors)
        vl4.addWidget(self._section_label("Recent Errors (last 10)"))
        self.error_panel = ErrorPanel()
        vl4.addWidget(self.error_panel)
        tabs.addTab(tab_errors, "Errors")

        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)

    def refresh(self):
        logger.info("Refreshing data...")
        try:
            services = load_service_status()
            self.service_table.load(services)

            last_signal = load_last_signal()
            self.signal_panel.load(last_signal)

            positions = load_positions()
            self.trades_table.load(positions)

            errors = load_errors()
            self.error_panel.load(errors)

            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._lbl_last_update.setText(f"Last update: {now}")
            self._status_bar.showMessage(
                f"Services: {len(services)} | Positions: {len(positions)} | Errors: {len(errors)}  —  next refresh in 60s"
            )
            logger.info("Refresh complete.")
        except Exception as e:
            logger.error("Refresh error: %s", e)
            self._status_bar.showMessage(f"ERROR during refresh: {e}")
