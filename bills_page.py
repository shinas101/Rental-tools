from PySide6.QtCore import QDate, Signal, QSize
from PySide6.QtWidgets import (
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QFormLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QStyle,
)

from utils import iso_from_qdate, money, today_qdate, tr, print_invoice, save_invoice_pdf


class ReturnDateDialog(QDialog):
    def __init__(self, parent=None, default_date=None, language="en"):
        super().__init__(parent)
        self.language = language
        self.setModal(True)
        self.return_date_edit = QDateEdit()
        self.return_date_edit.setCalendarPopup(True)
        self.return_date_edit.setDate(default_date or today_qdate())
        self._build_ui()

    def _build_ui(self):
        self.setWindowTitle(tr(self.language, "update_return_date"))
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.date_label = QLabel(tr(self.language, "actual_return_date"))
        form.addRow(self.date_label, self.return_date_edit)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def selected_date(self):
        return iso_from_qdate(self.return_date_edit.date())


class BillsPage(QWidget):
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
        self.title_label = QLabel()
        self.title_label.setObjectName("title")
        layout.addWidget(self.title_label)

        self.search_input = QLineEdit()
        layout.addWidget(self.search_input)

        self.table = QTableWidget(0, 10)
        self.table.setHorizontalHeaderLabels(["", "", "", "", "", "", "", "", "", ""])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)

        buttons = QHBoxLayout()
        self.print_btn = QPushButton()
        self.print_btn.setObjectName("primary")
        self.pdf_btn = QPushButton()
        self.edit_date_btn = QPushButton()
        self.undo_btn = QPushButton()
        self.print_btn.setIcon(self.style().standardIcon(QStyle.SP_FileIcon))
        self.pdf_btn.setIcon(self.style().standardIcon(QStyle.SP_DialogSaveButton))
        self.edit_date_btn.setIcon(self.style().standardIcon(QStyle.SP_DialogApplyButton))
        self.undo_btn.setIcon(self.style().standardIcon(QStyle.SP_ArrowBack))
        for button in (self.print_btn, self.pdf_btn, self.edit_date_btn, self.undo_btn):
            button.setIconSize(QSize(16, 16))
        buttons.addWidget(self.print_btn)
        buttons.addWidget(self.pdf_btn)
        buttons.addWidget(self.edit_date_btn)
        buttons.addWidget(self.undo_btn)
        buttons.addStretch()
        layout.addLayout(buttons)

        self.search_input.textChanged.connect(self.refresh)
        self.print_btn.clicked.connect(self.print_selected)
        self.pdf_btn.clicked.connect(self.save_selected_pdf)
        self.edit_date_btn.clicked.connect(self.edit_return_date)
        self.undo_btn.clicked.connect(self.undo_selected)

    def set_language(self, language):
        self.language = language
        self.retranslate_ui()

    def retranslate_ui(self):
        self.title_label.setText(tr(self.language, "bills"))
        self.search_input.setPlaceholderText(tr(self.language, "bills_search"))
        self.print_btn.setText(tr(self.language, "print_preview"))
        self.pdf_btn.setText(tr(self.language, "save_pdf"))
        self.edit_date_btn.setText(tr(self.language, "update_return_date"))
        self.undo_btn.setText(tr(self.language, "mark_not_returned"))
        self.table.setHorizontalHeaderLabels(
            [
                "Bill No",
                tr(self.language, "customer_name"),
                tr(self.language, "phone_number"),
                tr(self.language, "tool_name"),
                tr(self.language, "quantity"),
                tr(self.language, "rent_date"),
                tr(self.language, "return_date"),
                tr(self.language, "days"),
                tr(self.language, "rate_per_day"),
                tr(self.language, "amount"),
            ]
        )

    def refresh(self):
        self.table.setRowCount(0)
        for rental in self.db.returned_rentals(self.search_input.text()):
            row = self.table.rowCount()
            self.table.insertRow(row)
            rate = 0
            if rental["days"] and rental["quantity"]:
                rate = float(rental["amount"] or 0) / (rental["days"] * rental["quantity"])
            values = [
                rental["id"],
                rental["customer_name"],
                rental["phone"],
                rental["tool_name"],
                rental["quantity"],
                rental["rent_date"],
                rental["actual_return_date"] or rental["return_date"],
                rental["days"] or 0,
                money(rate),
                money(rental["amount"]),
            ]
            for col, value in enumerate(values):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))
        if self.table.rowCount():
            self.table.selectRow(0)

    def selected_invoice(self):
        items = self.table.selectedItems()
        if not items:
            QMessageBox.information(
                self,
                tr(self.language, "select_bill"),
                tr(self.language, "select_bill_first"),
            )
            return None
        row = items[0].row()
        return {
            "bill_no": self.table.item(row, 0).text(),
            "customer_name": self.table.item(row, 1).text(),
            "phone": self.table.item(row, 2).text(),
            "tool_name": self.table.item(row, 3).text(),
            "quantity": int(self.table.item(row, 4).text()),
            "rent_date": self.table.item(row, 5).text(),
            "return_date": self.table.item(row, 6).text(),
            "days": int(self.table.item(row, 7).text()),
            "rate_per_day": float(self.table.item(row, 8).text()),
            "amount": float(self.table.item(row, 9).text()),
        }

    def print_selected(self):
        data = self.selected_invoice()
        if data:
            print_invoice(self, data)

    def save_selected_pdf(self):
        data = self.selected_invoice()
        if data:
            save_invoice_pdf(self, data)

    def selected_rental_id(self):
        items = self.table.selectedItems()
        if not items:
            QMessageBox.information(
                self,
                tr(self.language, "select_bill"),
                tr(self.language, "select_bill_first"),
            )
            return None
        return int(self.table.item(items[0].row(), 0).text())

    def undo_selected(self):
        rental_id = self.selected_rental_id()
        if rental_id is None:
            return
        answer = QMessageBox.question(
            self,
            tr(self.language, "mark_not_returned"),
            tr(self.language, "move_back_active"),
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        try:
            self.db.undo_return_rental(rental_id)
            QMessageBox.information(
                self,
                tr(self.language, "updated"),
                tr(self.language, "rental_marked_not_returned"),
            )
            self.refresh()
            self.data_changed.emit()
        except ValueError as exc:
            QMessageBox.warning(self, tr(self.language, "cannot_update"), str(exc))

    def edit_return_date(self):
        rental_id = self.selected_rental_id()
        if rental_id is None:
            return
        row = self.table.selectedItems()[0].row()
        default_text = self.table.item(row, 6).text()
        default_date = QDate.fromString(default_text, "yyyy-MM-dd")
        if not default_date.isValid():
            default_date = today_qdate()
        dialog = ReturnDateDialog(self, default_date, self.language)
        if dialog.exec() != QDialog.Accepted:
            return
        try:
            self.db.update_return_date(rental_id, dialog.selected_date())
            QMessageBox.information(
                self,
                tr(self.language, "updated"),
                tr(self.language, "return_date_updated"),
            )
            self.refresh()
            self.data_changed.emit()
        except ValueError as exc:
            QMessageBox.warning(self, tr(self.language, "cannot_update"), str(exc))
