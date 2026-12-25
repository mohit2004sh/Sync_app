
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QStackedWidget,
)

# Import Sidebar
from app.ui.sidebar import Sidebar

# Import page classes
from app.ui.dashboard import Dashboard
from app.ui.device import Devices
from app.ui.patient import Patient
from app.ui.stimuli import Stimuli
from app.ui.experiment import Experiment
from app.ui.result import Result
from app.ui.setting import Setting


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sync Software App")
        self.setMinimumSize(1100, 700)

        self.setup_ui()

    def setup_ui(self):

        # 1. Main container
        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)

        # 2. Create Sidebar
        self.sidebar = Sidebar()

        # 3. Create page container
        self.pages = QStackedWidget()

        # 4. Create page objects
        self.page_widgets = {
            "Dashboard": Dashboard(),
            "Patients": Patient(),
            "Stimuli": Stimuli(),
            "Experiment": Experiment(),
            "Devices": Devices(),
            "Results": Result(),
            "Settings": Setting(),
        }

        # 5. Add pages to QStackedWidget
        for page in self.page_widgets.values():
            self.pages.addWidget(page)

        # 6. Connect Sidebar signal to navigation method
        self.sidebar.page_changed.connect(self.navigate_to)

        # 7. Combine Sidebar and pages
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.pages)

        self.setCentralWidget(central_widget)

        # 8. Open Dashboard initially
        self.navigate_to("Dashboard")

    # 9. Navigation method
    def navigate_to(self, page_name):

        page = self.page_widgets.get(page_name)

        if page is not None:

            self.pages.setCurrentWidget(page)

            self.sidebar.set_active_button(page_name)
