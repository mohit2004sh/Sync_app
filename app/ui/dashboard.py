
from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QPushButton,
    QFrame,
    QLabel,
    QListWidget,
    QScrollArea,
    QSizePolicy,
)


class Dashboard(QWidget):

    navigation_requested = Signal(str)

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):

        # Main layout
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)

        # Scroll area prevents vertical content from being clipped
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(20)

        scroll_area.setWidget(content)
        root_layout.addWidget(scroll_area)

        # --------------------------------
        # Dashboard Header
        # --------------------------------

        title = QLabel("Dashboard")
        title.setObjectName("dashboardTitle")

        subtitle = QLabel(
            "TMS Research & Synchronization System"
        )
        subtitle.setObjectName("dashboardSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # --------------------------------
        # Summary Cards
        # --------------------------------

        cards_layout = QGridLayout()
        cards_layout.setSpacing(15)

        cards = [
            ("Total Patients", "--"),
            ("Total Sessions", "--"),
            ("Connected Displays", "--"),
            ("Connected Devices", "--"),
        ]

        for index, (name, value) in enumerate(cards):

            card = QFrame()
            card.setObjectName("summaryCard")
            card.setMinimumHeight(115)
            card.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed
            )

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(18, 15, 18, 15)
            card_layout.setSpacing(10)

            name_label = QLabel(name)
            name_label.setObjectName("cardTitle")

            value_label = QLabel(value)
            value_label.setObjectName("cardValue")

            card_layout.addWidget(name_label)
            card_layout.addWidget(value_label)

            cards_layout.addWidget(
                card,
                index // 2,
                index % 2
            )

        main_layout.addLayout(cards_layout)

        # --------------------------------
        # Device Status
        # --------------------------------

        device_title = QLabel("Device Status")
        device_title.setObjectName("sectionTitle")

        main_layout.addWidget(device_title)

        devices = [
            ("MagVenture MagPro R30", "Not Configured"),
            ("Neuronavigation", "Not Configured"),
            ("MEP Device", "Not Configured"),
            ("Microphone", "Not Configured"),
            ("Camera", "Not Configured"),
        ]

        device_layout = QVBoxLayout()
        device_layout.setSpacing(10)

        for device_name, status in devices:

            device_row = QFrame()
            device_row.setObjectName("deviceRow")
            device_row.setFixedHeight(48)

            row_layout = QHBoxLayout(device_row)
            row_layout.setContentsMargins(15, 5, 15, 5)

            name_label = QLabel(device_name)
            name_label.setObjectName("deviceName")

            status_label = QLabel(status)
            status_label.setObjectName("deviceStatus")

            row_layout.addWidget(name_label)
            row_layout.addStretch()
            row_layout.addWidget(status_label)

            device_layout.addWidget(device_row)

        main_layout.addLayout(device_layout)

        # --------------------------------
        # Quick Actions
        # --------------------------------

        actions_title = QLabel("Quick Actions")
        actions_title.setObjectName("sectionTitle")

        main_layout.addWidget(actions_title)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(15)

        actions = ["Patients", "Stimuli", "Experiment"]

        for page_name in actions:

            button = QPushButton(page_name)
            button.setObjectName("actionButton")
            button.setMinimumHeight(48)

            button.clicked.connect(
                lambda checked=False, name=page_name:
                self.navigation_requested.emit(name)
            )

            actions_layout.addWidget(button)

        main_layout.addLayout(actions_layout)

        # --------------------------------
        # Recent Activity
        # --------------------------------

        activity_title = QLabel("Recent Activity")
        activity_title.setObjectName("sectionTitle")

        main_layout.addWidget(activity_title)

        self.activity_list = QListWidget()
        self.activity_list.setObjectName("activityList")

        self.activity_list.addItems([
            "Sample: Dashboard initialized",
            "Sample: Device detection not configured",
            "Sample: Waiting for experiment activity",
        ])

        self.activity_list.setMinimumHeight(130)
        self.activity_list.setMaximumHeight(160)

        main_layout.addWidget(self.activity_list)

        main_layout.addStretch()

        # --------------------------------
        # Dashboard Styling
        # --------------------------------

        self.setStyleSheet("""
            QLabel#dashboardTitle {
                color: white;
                font-size: 28px;
                font-weight: bold;
            }

            QLabel#dashboardSubtitle {
                color: #9CA3AF;
                font-size: 13px;
            }

            QFrame#summaryCard {
                background-color: #1E293B;
                border: 1px solid #334155;
                border-radius: 10px;
            }

            QLabel#cardTitle {
                color: #9CA3AF;
                font-size: 13px;
                background: transparent;
            }

            QLabel#cardValue {
                color: white;
                font-size: 26px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#sectionTitle {
                color: white;
                font-size: 20px;
                font-weight: bold;
            }

            QFrame#deviceRow {
                background-color: #1E293B;
                border-radius: 8px;
            }

            QLabel#deviceName {
                color: white;
                font-size: 13px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#deviceStatus {
                color: #FBBF24;
                font-size: 12px;
                background: transparent;
            }

            QPushButton#actionButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                padding: 10px;
            }

            QPushButton#actionButton:hover {
                background-color: #1D4ED8;
            }

            QListWidget#activityList {
                background-color: #1E293B;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 8px;
                font-size: 13px;
            }

            QListWidget#activityList::item {
                padding: 10px;
                border-bottom: 1px solid #334155;
            }

            QScrollArea {
                background: transparent;
            }

            QScrollArea QWidget#qt_scrollarea_viewport {
                background: transparent;
            }
        """)
