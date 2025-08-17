import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QHBoxLayout,
)
from PySide6.QtCore import Qt
from .ui.visitor_management import VisitorManagementWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Room Management System")
        self.setGeometry(100, 100, 800, 600)

        # Main container widget and layout
        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        self.setCentralWidget(main_widget)

        # Navigation panel
        nav_panel = QWidget()
        nav_layout = QVBoxLayout(nav_panel)
        nav_panel.setFixedWidth(200)

        nav_label = QLabel("Navigation")
        nav_label.setAlignment(Qt.AlignCenter)
        nav_layout.addWidget(nav_label)

        # Navigation buttons
        self.visitors_button = QPushButton("Manage Visitors")
        self.rooms_button = QPushButton("Manage Rooms")
        self.bookings_button = QPushButton("Manage Bookings")

        nav_layout.addWidget(self.visitors_button)
        nav_layout.addWidget(self.rooms_button)
        nav_layout.addWidget(self.bookings_button)
        nav_layout.addStretch()  # Pushes everything up

        # Main content area
        self.content_area = QWidget()
        self.content_layout = QVBoxLayout(self.content_area)

        self.welcome_label = QLabel("Welcome to the Room Management System")
        self.welcome_label.setAlignment(Qt.AlignCenter)
        self.content_layout.addWidget(self.welcome_label)

        # Add panels to main layout
        main_layout.addWidget(nav_panel)
        main_layout.addWidget(self.content_area)

        # Connect signals
        self.visitors_button.clicked.connect(self.show_visitor_management)

    def clear_content_area(self):
        for i in reversed(range(self.content_layout.count())):
            widget = self.content_layout.itemAt(i).widget()
            if widget is not None:
                widget.deleteLater()

    def show_visitor_management(self):
        self.clear_content_area()
        visitor_widget = VisitorManagementWidget()
        self.content_layout.addWidget(visitor_widget)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
