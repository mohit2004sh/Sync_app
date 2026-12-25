
import re
import sqlite3

from PySide6.QtCore import Qt, QDate
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QDialog,
    QDialogButtonBox,
    QComboBox,
    QDateEdit,
    QTextEdit,
    QMessageBox,
    QAbstractItemView,
)

from app.database.connection import initialize_database
from app.services import patient_service


# --------------------------------------------------
# Patient Add/Edit Dialog
# --------------------------------------------------

class PatientDialog(QDialog):

    def __init__(self, patient=None, parent=None):
        super().__init__(parent)

        self.patient = patient

        self.setWindowTitle(
            "Edit Patient" if patient else "Add New Patient"
        )

        self.setMinimumWidth(450)

        self.setup_ui()

        if patient:
            self.load_patient_data()

    def setup_ui(self):

        layout = QVBoxLayout(self)

        form = QFormLayout()
        form.setSpacing(12)

        # Research ID
        self.research_id_input = QLineEdit()
        self.research_id_input.setPlaceholderText(
            "Example: TMS-001"
        )

        # Full name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(
            "Enter patient name"
        )

        # Date of birth
        self.dob_input = QDateEdit()
        self.dob_input.setCalendarPopup(True)
        self.dob_input.setDisplayFormat("dd MMM yyyy")
        self.dob_input.setMinimumDate(QDate(1900, 1, 1))
        self.dob_input.setMaximumDate(QDate.currentDate())
        self.dob_input.setSpecialValueText("Not provided")
        self.dob_input.setDate(QDate(1900, 1, 1))

        # Gender
        self.gender_input = QComboBox()
        self.gender_input.addItems([
            "Not specified",
            "Male",
            "Female",
            "Other",
            "Prefer not to say"
        ])

        # Phone
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText(
            "Enter phone number"
        )

        # Email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText(
            "Enter email address"
        )

        # Notes
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText(
            "Optional research notes"
        )
        self.notes_input.setMaximumHeight(90)

        form.addRow("Research ID *", self.research_id_input)
        form.addRow("Full Name *", self.name_input)
        form.addRow("Date of Birth", self.dob_input)
        form.addRow("Gender", self.gender_input)
        form.addRow("Phone", self.phone_input)
        form.addRow("Email", self.email_input)
        form.addRow("Notes", self.notes_input)

        layout.addLayout(form)

        # Save / Cancel buttons
        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )

        self.buttons.accepted.connect(self.validate_and_accept)
        self.buttons.rejected.connect(self.reject)

        layout.addWidget(self.buttons)

    def load_patient_data(self):

        self.research_id_input.setText(
            self.patient["research_id"]
        )

        self.name_input.setText(
            self.patient["full_name"]
        )

        dob = self.patient["date_of_birth"]

        if dob:
            self.dob_input.setDate(
                QDate.fromString(dob, "yyyy-MM-dd")
            )

        gender = self.patient["gender"]

        if gender:
            index = self.gender_input.findText(gender)

            if index >= 0:
                self.gender_input.setCurrentIndex(index)

        self.phone_input.setText(
            self.patient["phone"] or ""
        )

        self.email_input.setText(
            self.patient["email"] or ""
        )

        self.notes_input.setPlainText(
            self.patient["notes"] or ""
        )

    def validate_and_accept(self):

        research_id = self.research_id_input.text().strip()
        full_name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()

        if not research_id:
            QMessageBox.warning(
                self,
                "Validation Error",
                "Research ID is required."
            )
            return

        if not full_name:
            QMessageBox.warning(
                self,
                "Validation Error",
                "Full name is required."
            )
            return

        if email and not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", email
        ):
            QMessageBox.warning(
                self,
                "Validation Error",
                "Please enter a valid email address."
            )
            return

        if phone and not re.fullmatch(
            r"[0-9+\-() ]{7,20}", phone
        ):
            QMessageBox.warning(
                self,
                "Validation Error",
                "Please enter a valid phone number."
            )
            return

        self.accept()

    def get_data(self):

        dob = self.dob_input.date()

        date_of_birth = (
            "" if dob == QDate(1900, 1, 1)
            else dob.toString("yyyy-MM-dd")
        )

        return {
            "research_id": self.research_id_input.text().strip(),
            "full_name": self.name_input.text().strip(),
            "date_of_birth": date_of_birth,
            "gender": self.gender_input.currentText(),
            "phone": self.phone_input.text().strip(),
            "email": self.email_input.text().strip(),
            "notes": self.notes_input.toPlainText().strip(),
        }


# --------------------------------------------------
# Patient Management Page
# --------------------------------------------------

class Patient(QWidget):

    def __init__(self):
        super().__init__()

        initialize_database()

        self.setup_ui()
        self.load_patients()

    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(18)

        # Header
        title = QLabel("Patient Management")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Register and manage research participant records"
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Search and actions
        toolbar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search by Research ID, name or phone..."
        )
        self.search_input.setMinimumHeight(42)

        self.search_input.textChanged.connect(
            self.search_patients
        )

        self.add_button = QPushButton("+ Add Patient")
        self.edit_button = QPushButton("Edit")
        self.delete_button = QPushButton("Delete")

        for button in (
            self.add_button,
            self.edit_button,
            self.delete_button
        ):
            button.setMinimumHeight(42)

        self.add_button.clicked.connect(self.add_patient)
        self.edit_button.clicked.connect(self.edit_patient)
        self.delete_button.clicked.connect(self.delete_patient)

        toolbar.addWidget(self.search_input, 1)
        toolbar.addWidget(self.add_button)
        toolbar.addWidget(self.edit_button)
        toolbar.addWidget(self.delete_button)

        main_layout.addLayout(toolbar)

        # Patient count
        self.count_label = QLabel("Total Patients: 0")
        self.count_label.setObjectName("countLabel")

        main_layout.addWidget(self.count_label)

        # Patient table
        self.patient_table = QTableWidget()

        self.patient_table.setColumnCount(6)

        self.patient_table.setHorizontalHeaderLabels([
            "Research ID",
            "Full Name",
            "Date of Birth",
            "Gender",
            "Phone",
            "Email"
        ])

        self.patient_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.patient_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.patient_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.patient_table.setAlternatingRowColors(True)

        self.patient_table.verticalHeader().setVisible(False)

        header = self.patient_table.horizontalHeader()
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        main_layout.addWidget(self.patient_table)

        # Double-click to edit
        self.patient_table.cellDoubleClicked.connect(
            lambda row, column: self.edit_patient()
        )

        # Styling
        self.setStyleSheet("""
            QLabel#pageTitle {
                color: white;
                font-size: 28px;
                font-weight: bold;
            }

            QLabel#pageSubtitle {
                color: #9CA3AF;
                font-size: 13px;
            }

            QLabel#countLabel {
                color: #CBD5E1;
                font-size: 13px;
                font-weight: bold;
            }

            QLineEdit {
                background-color: #1E293B;
                color: white;
                border: 1px solid #334155;
                border-radius: 7px;
                padding: 8px;
            }

            QPushButton {
                background-color: #334155;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 8px 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #475569;
            }

            QPushButton#unused {
                background-color: #2563EB;
            }

            QTableWidget {
                background-color: #1E293B;
                alternate-background-color: #263449;
                color: white;
                gridline-color: #334155;
                border: 1px solid #334155;
                border-radius: 8px;
                selection-background-color: #2563EB;
                selection-color: white;
            }

            QHeaderView::section {
                background-color: #334155;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)

        self.add_button.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: white;
                border-radius: 7px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)

    # ----------------------------------------------
    # Load patients
    # ----------------------------------------------

    def load_patients(self, patients=None):

        if patients is None:
            patients = patient_service.get_all_patients()

        self.patient_table.setRowCount(0)

        for patient in patients:

            row = self.patient_table.rowCount()
            self.patient_table.insertRow(row)

            values = [
                patient["research_id"],
                patient["full_name"],
                patient["date_of_birth"] or "Not provided",
                patient["gender"] or "Not specified",
                patient["phone"] or "-",
                patient["email"] or "-"
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))
                item.setFlags(
                    item.flags() &
                    ~Qt.ItemFlag.ItemIsEditable
                )

                if column == 0:
                    item.setData(
                        Qt.ItemDataRole.UserRole,
                        patient["id"]
                    )

                self.patient_table.setItem(
                    row,
                    column,
                    item
                )

        self.count_label.setText(
            f"Total Patients: {len(patients)}"
        )

    # ----------------------------------------------
    # Get selected patient ID
    # ----------------------------------------------

    def get_selected_patient_id(self):

        row = self.patient_table.currentRow()

        if row < 0:
            return None

        item = self.patient_table.item(row, 0)

        return item.data(Qt.ItemDataRole.UserRole)

    # ----------------------------------------------
    # Add patient
    # ----------------------------------------------

    def add_patient(self):

        dialog = PatientDialog(parent=self)

        if dialog.exec() == QDialog.DialogCode.Accepted:

            data = dialog.get_data()

            try:
                patient_service.add_patient(data)

                QMessageBox.information(
                    self,
                    "Success",
                    "Patient added successfully."
                )

                self.load_patients()

            except sqlite3.IntegrityError:

                QMessageBox.warning(
                    self,
                    "Duplicate Research ID",
                    "This Research ID already exists."
                )

            except sqlite3.Error as error:

                QMessageBox.critical(
                    self,
                    "Database Error",
                    str(error)
                )

    # ----------------------------------------------
    # Edit patient
    # ----------------------------------------------

    def edit_patient(self):

        patient_id = self.get_selected_patient_id()

        if patient_id is None:
            QMessageBox.warning(
                self,
                "Select Patient",
                "Please select a patient to edit."
            )
            return

        patient = patient_service.get_patient_by_id(
            patient_id
        )

        if patient is None:
            QMessageBox.warning(
                self,
                "Patient Not Found",
                "The selected patient no longer exists."
            )
            self.load_patients()
            return

        dialog = PatientDialog(patient, self)

        if dialog.exec() == QDialog.DialogCode.Accepted:

            data = dialog.get_data()

            try:
                patient_service.update_patient(
                    patient_id,
                    data
                )

                QMessageBox.information(
                    self,
                    "Success",
                    "Patient updated successfully."
                )

                self.load_patients()

            except sqlite3.IntegrityError:

                QMessageBox.warning(
                    self,
                    "Duplicate Research ID",
                    "This Research ID already exists."
                )

            except sqlite3.Error as error:

                QMessageBox.critical(
                    self,
                    "Database Error",
                    str(error)
                )

    # ----------------------------------------------
    # Delete patient
    # ----------------------------------------------

    def delete_patient(self):

        patient_id = self.get_selected_patient_id()

        if patient_id is None:
            QMessageBox.warning(
                self,
                "Select Patient",
                "Please select a patient to delete."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this patient?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:

            try:
                patient_service.delete_patient(patient_id)

                QMessageBox.information(
                    self,
                    "Success",
                    "Patient deleted successfully."
                )

                self.load_patients()

            except sqlite3.Error as error:

                QMessageBox.critical(
                    self,
                    "Database Error",
                    str(error)
                )

    # ----------------------------------------------
    # Search patients
    # ----------------------------------------------

    def search_patients(self, text):

        if not text.strip():

            self.load_patients()
            return

        try:
            patients = patient_service.search_patients(text)
            self.load_patients(patients)

        except sqlite3.Error as error:

            QMessageBox.critical(
                self,
                "Search Error",
                str(error)
            )
