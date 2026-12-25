
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    QLabel,
)


class Sidebar(QWidget):

    # Signal sends the selected page name to MainWindow
    page_changed = Signal(str)

    def __init__(self):
        super().__init__()

        self.setFixedWidth(220)

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout(self)

        # Application logo
        logo = QLabel("SYNC SYSTEM")

        logo.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            color: white;
        """)

        layout.addWidget(logo)

        # Navigation buttons
        self.buttons = {}

        page_names = [
            "Dashboard",
            "Patients",
            "Stimuli",
            "Experiment",
            "Devices",
            "Results",
            "Settings",
        ]

        for page_name in page_names:

            button = QPushButton(page_name)

            button.setCursor(
                __import__("PySide6.QtCore", fromlist=["Qt"]).Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, name=page_name:
                self.page_changed.emit(name)
            )

            self.buttons[page_name] = button

            layout.addWidget(button)

        layout.addStretch()

        self.setStyleSheet("""
            QWidget {
                background-color: #111824;
                color: white;
                font-family: Segoe UI;
            }

            QPushButton {
                background-color: #1F2937;
                color: white;
                border: none;
                padding: 12px;
                text-align: left;
                border-radius: 6px;
            }

            QPushButton:hover {
                background-color: #374151;
            }
        """)

    def set_active_button(self, page_name):

        for name, button in self.buttons.items():

            if name == page_name:

                button.setStyleSheet("""
                    background-color: #2563EB;
                    color: white;
                    font-weight: bold;
                    padding: 12px;
                    text-align: left;
                    border-radius: 6px;
                """)

            else:

                button.setStyleSheet("""
                    background-color: #1F2937;
                    color: white;
                    padding: 12px;
                    text-align: left;
                    border-radius: 6px;
                """)
