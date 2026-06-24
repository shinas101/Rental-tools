import sys

from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
    QStyle,
)

from bills_page import BillsPage
from dashboard_page import DashboardPage
from database import Database
from rent_page import RentPage
from rentals_page import RentalsPage
from tools_page import ToolsPage
from utils import app_stylesheet, apply_theme, tr


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.language = "en"
        self.theme = "dark"
        self.resize(1180, 720)
        self._build_ui()
        self.apply_preferences()
        self.refresh_all()

    def _build_ui(self):
        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        topbar = QFrame()
        topbar.setObjectName("topbar")
        topbar_layout = QHBoxLayout(topbar)
        topbar_layout.setContentsMargins(16, 10, 16, 10)
        topbar_layout.setSpacing(12)

        self.app_label = QLabel()
        self.app_label.setStyleSheet("font-size: 15pt; font-weight: 800;")
        topbar_layout.addWidget(self.app_label)
        topbar_layout.addStretch()

        self.language_label = QLabel()
        self.language_label.setObjectName("muted")
        self.language_combo = QComboBox()
        self.language_combo.addItem("English", "en")
        self.language_combo.addItem("Malayalam", "ml")
        self.language_combo.setMinimumWidth(120)
        self.theme_label = QLabel()
        self.theme_label.setObjectName("muted")
        self.theme_combo = QComboBox()
        self.theme_combo.addItem("Dark", "dark")
        self.theme_combo.addItem("Light", "light")
        self.theme_combo.setMinimumWidth(100)

        topbar_layout.addWidget(self.language_label)
        topbar_layout.addWidget(self.language_combo)
        topbar_layout.addWidget(self.theme_label)
        topbar_layout.addWidget(self.theme_combo)

        root_layout.addWidget(topbar)

        content = QWidget()
        main_layout = QHBoxLayout(content)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(224)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(14, 18, 14, 18)
        sidebar_layout.setSpacing(8)

        self.brand_label = QLabel()
        brand = self.brand_label
        brand.setAlignment(Qt.AlignCenter)
        brand.setStyleSheet("font-size: 16pt; font-weight: 800; padding: 8px;")
        sidebar_layout.addWidget(brand)

        self.stack = QStackedWidget()
        self.dashboard_page = DashboardPage(self.db)
        self.tools_page = ToolsPage(self.db)
        self.rent_page = RentPage(self.db)
        self.rentals_page = RentalsPage(self.db)
        self.bills_page = BillsPage(self.db)
        self.pages = [
            ("dashboard", self.dashboard_page),
            ("tools", self.tools_page),
            ("rent_tool", self.rent_page),
            ("active_rentals", self.rentals_page),
            ("bills", self.bills_page),
        ]

        self.nav_buttons = []
        for index, (key, page) in enumerate(self.pages):
            button = QPushButton()
            button.setCheckable(True)
            button.setMinimumHeight(42)
            if key == "dashboard":
                button.setIcon(self.style().standardIcon(QStyle.SP_DesktopIcon))
            elif key == "tools":
                button.setIcon(self.style().standardIcon(QStyle.SP_FileIcon))
            elif key == "rent_tool":
                button.setIcon(self.style().standardIcon(QStyle.SP_DialogApplyButton))
            elif key == "active_rentals":
                button.setIcon(self.style().standardIcon(QStyle.SP_FileDialogDetailedView))
            elif key == "bills":
                button.setIcon(self.style().standardIcon(QStyle.SP_DialogSaveButton))
            button.setIconSize(QSize(16, 16))
            button.setProperty("nav", True)
            button.clicked.connect(lambda checked=False, i=index: self.show_page(i))
            sidebar_layout.addWidget(button)
            self.nav_buttons.append(button)
            self.stack.addWidget(page)
        sidebar_layout.addStretch()

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack, 1)
        root_layout.addWidget(content, 1)
        self.setCentralWidget(root)

        self.tools_page.data_changed.connect(self.refresh_all)
        self.rent_page.data_changed.connect(self.refresh_all)
        self.rentals_page.data_changed.connect(self.refresh_all)
        self.bills_page.data_changed.connect(self.refresh_all)
        self.language_combo.currentIndexChanged.connect(self.on_language_changed)
        self.theme_combo.currentIndexChanged.connect(self.on_theme_changed)
        self.show_page(0)
        self.retranslate_ui()

    def apply_preferences(self):
        app = QApplication.instance()
        apply_theme(app, self.theme)
        app.setStyleSheet(app_stylesheet(self.theme))
        self.setWindowTitle(tr(self.language, "app_name"))

    def set_language(self, language):
        self.language = language
        self.retranslate_ui()
        for _, page in self.pages:
            if hasattr(page, "set_language"):
                page.set_language(language)
        self.refresh_all()

    def set_theme(self, theme):
        self.theme = theme
        self.apply_preferences()

    def on_language_changed(self, *_):
        language = self.language_combo.currentData()
        if language and language != self.language:
            self.set_language(language)

    def on_theme_changed(self, *_):
        theme = self.theme_combo.currentData()
        if theme and theme != self.theme:
            self.set_theme(theme)

    def retranslate_ui(self):
        self.setWindowTitle(tr(self.language, "app_name"))
        self.app_label.setText(tr(self.language, "app_name"))
        self.brand_label.setText(tr(self.language, "app_name"))
        self.language_label.setText(tr(self.language, "language"))
        self.theme_label.setText(tr(self.language, "theme"))
        self.language_combo.setItemText(0, tr(self.language, "english"))
        self.language_combo.setItemText(1, tr(self.language, "malayalam"))
        self.theme_combo.setItemText(0, tr(self.language, "dark"))
        self.theme_combo.setItemText(1, tr(self.language, "light"))
        for index, (key, _) in enumerate(self.pages):
            self.nav_buttons[index].setText(tr(self.language, key))
        current_lang_index = self.language_combo.findData(self.language)
        if current_lang_index >= 0 and self.language_combo.currentIndex() != current_lang_index:
            self.language_combo.blockSignals(True)
            self.language_combo.setCurrentIndex(current_lang_index)
            self.language_combo.blockSignals(False)
        current_theme_index = self.theme_combo.findData(self.theme)
        if current_theme_index >= 0 and self.theme_combo.currentIndex() != current_theme_index:
            self.theme_combo.blockSignals(True)
            self.theme_combo.setCurrentIndex(current_theme_index)
            self.theme_combo.blockSignals(False)

    def show_page(self, index):
        self.stack.setCurrentIndex(index)
        for button_index, button in enumerate(self.nav_buttons):
            button.setChecked(button_index == index)
        page = self.pages[index][1]
        if hasattr(page, "retranslate_ui"):
            page.retranslate_ui()
        page.refresh()
        

    def refresh_all(self):
        for _, page in self.pages:
            page.refresh()


def main():
    app = QApplication(sys.argv)
    apply_theme(app, "dark")
    app.setStyleSheet(app_stylesheet("dark"))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
