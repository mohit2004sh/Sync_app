
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout


class Experiment(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("Device Monitoring")
        title.setStyleSheet("font-size: 26px; font-weight: bold;")

        layout.addWidget(title)

        self.setLayout(layout)
