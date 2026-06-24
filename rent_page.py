from PySide6.QtCore import Signal, QSize
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
    QStyle,
)

from utils import iso_from_qdate, money, today_qdate, tr


class RentPage(QWidget):
    data_changed = Signal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.language = "en"
        self.setObjectName("page")
        self._build_ui()
        self.retranslate_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)
        self.title_label = QLabel()
        self.title_label.setObjectName("title")
        layout.addWidget(self.title_label)

        form = QFormLayout()
        self.customer_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.tool_combo = QComboBox()
        self.qty_input = QSpinBox()
        self.qty_input.setRange(1, 1_000_000)
        self.rent_date = QDateEdit()
        self.rent_date.setCalendarPopup(True)
        self.rent_date.setDate(today_qdate())
        self.return_date = QDateEdit()
        self.return_date.setCalendarPopup(True)
        self.return_date.setDate(today_qdate().addDays(1))

        self.customer_label = QLabel()
        self.phone_label = QLabel()
        self.tool_label = QLabel()
        self.qty_label = QLabel()
        self.rent_date_label = QLabel()
        self.return_date_label = QLabel()
        form.addRow(self.customer_label, self.customer_input)
        form.addRow(self.phone_label, self.phone_input)
        form.addRow(self.tool_label, self.tool_combo)
        form.addRow(self.qty_label, self.qty_input)
        form.addRow(self.rent_date_label, self.rent_date)
        form.addRow(self.return_date_label, self.return_date)
        layout.addLayout(form)

        actions = QHBoxLayout()
        self.rent_btn = QPushButton()
        self.rent_btn.setObjectName("primary")
        self.clear_btn = QPushButton()
        self.rent_btn.setIcon(self.style().standardIcon(QStyle.SP_DialogApplyButton))
        self.clear_btn.setIcon(self.style().standardIcon(QStyle.SP_BrowserReload))
        self.rent_btn.setIconSize(QSize(16, 16))
        self.clear_btn.setIconSize(QSize(16, 16))
        actions.addWidget(self.rent_btn)
        actions.addWidget(self.clear_btn)
        actions.addStretch()
        layout.addLayout(actions)
        layout.addStretch()

        self.rent_btn.clicked.connect(self.rent_tool)
        self.clear_btn.clicked.connect(self.clear_form)

    def set_language(self, language):
        self.language = language
        self.retranslate_ui()

    def retranslate_ui(self):
        self.title_label.setText(tr(self.language, "rent_tool"))
        self.customer_label.setText(tr(self.language, "customer_name"))
        self.phone_label.setText(tr(self.language, "phone_number"))
        self.tool_label.setText(tr(self.language, "tool"))
        self.qty_label.setText(tr(self.language, "quantity"))
        self.rent_date_label.setText(tr(self.language, "rent_date"))
        self.return_date_label.setText(tr(self.language, "expected_return_date"))
        self.rent_btn.setText(tr(self.language, "rent_tool"))
        self.clear_btn.setText(tr(self.language, "clear"))

    def refresh(self):
        current = self.tool_combo.currentData()
        self.tool_combo.clear()
        for tool in self.db.active_tools():
            label = (
                f"{tool['name']} - {tr(self.language, 'available_qty')}: {tool['available_qty']} - "
                f"{tr(self.language, 'rate_per_day')}: {money(tool['rate_per_day'])}"
            )
            self.tool_combo.addItem(label, tool["name"])
        index = self.tool_combo.findData(current)
        if index >= 0:
            self.tool_combo.setCurrentIndex(index)

    def validate_form(self):
        if not self.customer_input.text().strip():
            QMessageBox.warning(
                self,
                tr(self.language, "missing_customer"),
                tr(self.language, "enter_customer_name"),
            )
            return False
        if not self.phone_input.text().strip():
            QMessageBox.warning(
                self,
                tr(self.language, "missing_phone"),
                tr(self.language, "enter_phone_number"),
            )
            return False
        if self.tool_combo.currentData() is None:
            QMessageBox.warning(
                self,
                tr(self.language, "no_tool_available"),
                tr(self.language, "add_available_tool_first"),
            )
            return False
        if self.return_date.date() < self.rent_date.date():
            QMessageBox.warning(
                self,
                tr(self.language, "invalid_date"),
                tr(self.language, "return_before_rent"),
            )
            return False
        return True

    def rent_tool(self):
        if not self.validate_form():
            return
        try:
            self.db.rent_tool(
                self.customer_input.text(),
                self.phone_input.text(),
                self.tool_combo.currentData(),
                self.qty_input.value(),
                iso_from_qdate(self.rent_date.date()),
                iso_from_qdate(self.return_date.date()),
            )
            QMessageBox.information(
                self,
                tr(self.language, "rented"),
                tr(self.language, "tool_rented_successfully"),
            )
            self.clear_form()
            self.refresh()
            self.data_changed.emit()
        except ValueError as exc:
            QMessageBox.warning(self, tr(self.language, "cannot_rent"), str(exc))

    def clear_form(self):
        self.customer_input.clear()
        self.phone_input.clear()
        self.qty_input.setValue(1)
        self.rent_date.setDate(today_qdate())
        self.return_date.setDate(today_qdate().addDays(1))
