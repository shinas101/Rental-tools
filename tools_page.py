import sqlite3

from PySide6.QtCore import Signal, QSize
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QLabel,
    QStyle,
)

from utils import money, tr


class ToolsPage(QWidget):
    data_changed = Signal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.language = "en"
        self.selected_id = None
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
        self.name_input = QLineEdit()
        self.qty_input = QSpinBox()
        self.qty_input.setRange(0, 1_000_000)
        self.rate_input = QDoubleSpinBox()
        self.rate_input.setRange(0, 1_000_000)
        self.rate_input.setDecimals(2)
        self.rate_input.setPrefix("")
        self.name_label = QLabel()
        self.qty_label = QLabel()
        self.rate_label = QLabel()
        form.addRow(self.name_label, self.name_input)
        form.addRow(self.qty_label, self.qty_input)
        form.addRow(self.rate_label, self.rate_input)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        self.add_btn = QPushButton()
        self.add_btn.setObjectName("primary")
        self.update_btn = QPushButton()
        self.delete_btn = QPushButton()
        self.delete_btn.setObjectName("danger")
        self.clear_btn = QPushButton()
        self.add_btn.setIcon(self.style().standardIcon(QStyle.SP_FileIcon))
        self.update_btn.setIcon(self.style().standardIcon(QStyle.SP_DialogApplyButton))
        self.delete_btn.setIcon(self.style().standardIcon(QStyle.SP_TrashIcon))
        self.clear_btn.setIcon(self.style().standardIcon(QStyle.SP_BrowserReload))
        for button in (self.add_btn, self.update_btn, self.delete_btn, self.clear_btn):
            button.setIconSize(QSize(16, 16))
        buttons.addWidget(self.add_btn)
        buttons.addWidget(self.update_btn)
        buttons.addWidget(self.delete_btn)
        buttons.addWidget(self.clear_btn)
        buttons.addStretch()
        layout.addLayout(buttons)

        self.table = QTableWidget(0, 4)
        self.table_headers = [
            self.table.horizontalHeaderItem(i) for i in range(self.table.columnCount())
        ]
        self.table.setHorizontalHeaderLabels(["ID", "", "", ""])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)

        self.add_btn.clicked.connect(self.add_tool)
        self.update_btn.clicked.connect(self.update_tool)
        self.delete_btn.clicked.connect(self.delete_tool)
        self.clear_btn.clicked.connect(self.clear_form)
        self.table.itemSelectionChanged.connect(self.load_selected)

    def set_language(self, language):
        self.language = language
        self.retranslate_ui()

    def retranslate_ui(self):
        self.title_label.setText(tr(self.language, "tools"))
        self.name_label.setText(tr(self.language, "tool_name"))
        self.qty_label.setText(tr(self.language, "available_qty"))
        self.rate_label.setText(tr(self.language, "rate_per_day"))
        self.add_btn.setText(tr(self.language, "add_tool"))
        self.update_btn.setText(tr(self.language, "edit_tool"))
        self.delete_btn.setText(tr(self.language, "delete_tool"))
        self.clear_btn.setText(tr(self.language, "clear"))
        self.table.setHorizontalHeaderLabels(
            [
                "ID",
                tr(self.language, "tool_name"),
                tr(self.language, "available_qty"),
                tr(self.language, "rate_per_day"),
            ]
        )

    def refresh(self):
        self.table.setRowCount(0)
        for row_data in self.db.all_tools():
            row = self.table.rowCount()
            self.table.insertRow(row)
            values = [
                row_data["id"],
                row_data["name"],
                row_data["available_qty"],
                money(row_data["rate_per_day"]),
            ]
            for col, value in enumerate(values):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))
        self.table.hideColumn(0)

    def validate_form(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(
                self,
                tr(self.language, "missing_tool_name"),
                tr(self.language, "enter_tool_name"),
            )
            return False
        return True

    def add_tool(self):
        if not self.validate_form():
            return
        try:
            self.db.add_tool(
                self.name_input.text(),
                self.qty_input.value(),
                self.rate_input.value(),
            )
            self.clear_form()
            self.refresh()
            self.data_changed.emit()
        except sqlite3.IntegrityError:
            QMessageBox.warning(
                self,
                tr(self.language, "duplicate_tool"),
                tr(self.language, "tool_exists"),
            )

    def update_tool(self):
        if not self.selected_id:
            QMessageBox.information(
                self,
                tr(self.language, "select_tool"),
                tr(self.language, "select_tool_edit"),
            )
            return
        if not self.validate_form():
            return
        try:
            self.db.update_tool(
                self.selected_id,
                self.name_input.text(),
                self.qty_input.value(),
                self.rate_input.value(),
            )
            self.clear_form()
            self.refresh()
            self.data_changed.emit()
        except sqlite3.IntegrityError:
            QMessageBox.warning(
                self,
                tr(self.language, "duplicate_tool"),
                tr(self.language, "tool_exists"),
            )

    def delete_tool(self):
        if not self.selected_id:
            QMessageBox.information(
                self,
                tr(self.language, "select_tool"),
                tr(self.language, "select_tool_delete"),
            )
            return
        answer = QMessageBox.question(
            self,
            tr(self.language, "delete_tool"),
            tr(self.language, "delete_selected_tool"),
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        try:
            self.db.delete_tool(self.selected_id)
            self.clear_form()
            self.refresh()
            self.data_changed.emit()
        except ValueError as exc:
            QMessageBox.warning(self, tr(self.language, "cannot_delete"), str(exc))

    def load_selected(self):
        items = self.table.selectedItems()
        if not items:
            return
        row = items[0].row()
        self.selected_id = int(self.table.item(row, 0).text())
        self.name_input.setText(self.table.item(row, 1).text())
        self.qty_input.setValue(int(self.table.item(row, 2).text()))
        self.rate_input.setValue(float(self.table.item(row, 3).text()))

    def clear_form(self):
        self.selected_id = None
        self.name_input.clear()
        self.qty_input.setValue(0)
        self.rate_input.setValue(0)
        self.table.clearSelection()
