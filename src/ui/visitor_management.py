from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableView,
    QDialog,
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
    QMessageBox,
)
from PySide6.QtGui import QStandardItemModel, QStandardItem
from PySide6.QtCore import Qt

from ..database.database import SessionLocal
from ..database.models import Visitors


class VisitorDialog(QDialog):
    def __init__(self, visitor=None):
        super().__init__()
        self.visitor = visitor
        if visitor:
            self.setWindowTitle("Edit Visitor")
        else:
            self.setWindowTitle("Add Visitor")

        self.layout = QVBoxLayout(self)
        self.form_layout = QFormLayout()

        self.personnel_no_edit = QLineEdit()
        self.full_name_edit = QLineEdit()
        self.rank_category_edit = QLineEdit()
        self.rank_edit = QLineEdit()
        self.service_state_edit = QLineEdit()
        self.service_category_edit = QLineEdit()
        self.unit_edit = QLineEdit()
        self.icard_no_edit = QLineEdit()
        self.mobile_no_edit = QLineEdit()

        self.form_layout.addRow("Personnel No:", self.personnel_no_edit)
        self.form_layout.addRow("Full Name:", self.full_name_edit)
        self.form_layout.addRow("Rank Category:", self.rank_category_edit)
        self.form_layout.addRow("Rank:", self.rank_edit)
        self.form_layout.addRow("Service State:", self.service_state_edit)
        self.form_layout.addRow("Service Category:", self.service_category_edit)
        self.form_layout.addRow("Unit:", self.unit_edit)
        self.form_layout.addRow("ICard No:", self.icard_no_edit)
        self.form_layout.addRow("Mobile No:", self.mobile_no_edit)

        self.layout.addLayout(self.form_layout)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        self.layout.addWidget(self.button_box)

        if visitor:
            self.personnel_no_edit.setText(visitor.personnel_no)
            self.personnel_no_edit.setReadOnly(True) # Prevent editing primary key
            self.full_name_edit.setText(visitor.full_name)
            self.rank_category_edit.setText(visitor.rank_category)
            self.rank_edit.setText(visitor.rank)
            self.service_state_edit.setText(visitor.service_state)
            self.service_category_edit.setText(visitor.service_category)
            self.unit_edit.setText(visitor.unit)
            self.icard_no_edit.setText(visitor.icard_no)
            self.mobile_no_edit.setText(visitor.mobile_no)

    def get_data(self):
        return {
            "personnel_no": self.personnel_no_edit.text(),
            "full_name": self.full_name_edit.text(),
            "rank_category": self.rank_category_edit.text(),
            "rank": self.rank_edit.text(),
            "service_state": self.service_state_edit.text(),
            "service_category": self.service_category_edit.text(),
            "unit": self.unit_edit.text(),
            "icard_no": self.icard_no_edit.text(),
            "mobile_no": self.mobile_no_edit.text(),
        }


class VisitorManagementWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)

        # Table View for visitors
        self.table_view = QTableView()
        self.model = QStandardItemModel()
        self.model.setHorizontalHeaderLabels([
            "Personnel No", "Full Name", "Rank", "Unit", "Mobile No"
        ])
        self.table_view.setModel(self.model)
        self.layout.addWidget(self.table_view)

        # Buttons for actions
        self.button_layout = QHBoxLayout()
        self.add_button = QPushButton("Add Visitor")
        self.edit_button = QPushButton("Edit Visitor")
        self.delete_button = QPushButton("Delete Visitor")
        self.button_layout.addWidget(self.add_button)
        self.button_layout.addWidget(self.edit_button)
        self.button_layout.addWidget(self.delete_button)
        self.layout.addLayout(self.button_layout)

        # Connect signals
        self.add_button.clicked.connect(self.add_visitor)
        self.edit_button.clicked.connect(self.edit_visitor)
        self.delete_button.clicked.connect(self.delete_visitor)

        self.load_visitors()

    def load_visitors(self):
        self.model.removeRows(0, self.model.rowCount())
        session = SessionLocal()
        visitors = session.query(Visitors).all()
        for visitor in visitors:
            row = [
                QStandardItem(visitor.personnel_no),
                QStandardItem(visitor.full_name),
                QStandardItem(visitor.rank),
                QStandardItem(visitor.unit),
                QStandardItem(visitor.mobile_no),
            ]
            self.model.appendRow(row)
        session.close()

    def add_visitor(self):
        dialog = VisitorDialog()
        if dialog.exec():
            data = dialog.get_data()
            if not data['personnel_no'] or not data['full_name']:
                QMessageBox.warning(self, "Warning", "Personnel No and Full Name are required.")
                return

            session = SessionLocal()
            existing_visitor = session.query(Visitors).filter_by(personnel_no=data['personnel_no']).first()
            if existing_visitor:
                QMessageBox.warning(self, "Warning", "A visitor with this Personnel No already exists.")
                session.close()
                return

            new_visitor = Visitors(**data)
            session.add(new_visitor)
            session.commit()
            session.close()
            self.load_visitors()

    def edit_visitor(self):
        selected_rows = self.table_view.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Warning", "Please select a visitor to edit.")
            return

        row_index = selected_rows[0].row()
        personnel_no = self.model.item(row_index, 0).text()

        session = SessionLocal()
        visitor_to_edit = session.query(Visitors).filter_by(personnel_no=personnel_no).first()
        session.close()

        if not visitor_to_edit:
            QMessageBox.critical(self, "Error", "Visitor not found in database.")
            return

        dialog = VisitorDialog(visitor=visitor_to_edit)
        if dialog.exec():
            data = dialog.get_data()
            session = SessionLocal()
            visitor_to_update = session.query(Visitors).filter_by(personnel_no=data['personnel_no']).first()

            visitor_to_update.full_name = data['full_name']
            visitor_to_update.rank_category = data['rank_category']
            visitor_to_update.rank = data['rank']
            visitor_to_update.service_state = data['service_state']
            visitor_to_update.service_category = data['service_category']
            visitor_to_update.unit = data['unit']
            visitor_to_update.icard_no = data['icard_no']
            visitor_to_update.mobile_no = data['mobile_no']

            session.commit()
            session.close()
            self.load_visitors()

    def delete_visitor(self):
        selected_rows = self.table_view.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Warning", "Please select a visitor to delete.")
            return

        row_index = selected_rows[0].row()
        personnel_no = self.model.item(row_index, 0).text()

        reply = QMessageBox.question(self, 'Delete Visitor',
                                     f"Are you sure you want to delete visitor {personnel_no}?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            session = SessionLocal()
            visitor_to_delete = session.query(Visitors).filter_by(personnel_no=personnel_no).first()
            if visitor_to_delete:
                session.delete(visitor_to_delete)
                session.commit()
            session.close()
            self.load_visitors()
