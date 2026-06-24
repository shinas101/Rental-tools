from PySide6.QtCore import QDate, Signal, QSize
from PySide6.QtWidgets import (
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QHeaderView,
    QFormLayout,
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

from utils import iso_from_qdate, money, print_invoice, rental_days, save_invoice_pdf, today_qdate, tr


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
        self.setWindowTitle(tr(self.language, "return_tool"))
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


class RentalsPage(QWidget):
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

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["ID", "", "", "", "", "", ""])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)

        buttons = QHBoxLayout()
        self.return_btn = QPushButton()
        self.return_btn.setObjectName("primary")
        self.print_btn = QPushButton()
        self.pdf_btn = QPushButton()
        style = self.style()
        self.return_btn.setIcon(style.standardIcon(QStyle.SP_DialogApplyButton))
        self.print_btn.setIcon(style.standardIcon(QStyle.SP_FileIcon))
        self.pdf_btn.setIcon(style.standardIcon(QStyle.SP_DialogSaveButton))
        for button in (self.return_btn, self.print_btn, self.pdf_btn):
            button.setIconSize(QSize(16, 16))
        buttons.addWidget(self.return_btn)
        buttons.addWidget(self.print_btn)
        buttons.addWidget(self.pdf_btn)
        buttons.addStretch()
        layout.addLayout(buttons)

        self.search_input.textChanged.connect(self.refresh)
        self.return_btn.clicked.connect(self.return_tool)
        self.print_btn.clicked.connect(self.print_selected)
        self.pdf_btn.clicked.connect(self.save_selected_pdf)

    def set_language(self, language):
        self.language = language
        self.retranslate_ui()

    def retranslate_ui(self):
        self.title_label.setText(tr(self.language, "active_rentals"))
        self.search_input.setPlaceholderText(tr(self.language, "active_rentals_search"))
        self.return_btn.setText(tr(self.language, "return_tool"))
        self.print_btn.setText(tr(self.language, "print_preview"))
        self.pdf_btn.setText(tr(self.language, "save_pdf"))
        self.table.setHorizontalHeaderLabels(
            [
                "ID",
                tr(self.language, "customer_name"),
                tr(self.language, "phone_number"),
                tr(self.language, "tool_name"),
                tr(self.language, "quantity"),
                tr(self.language, "rent_date"),
                tr(self.language, "expected_return_date"),
            ]
        )

    def refresh(self):
        self.table.setRowCount(0)
        for rental in self.db.active_rentals(self.search_input.text()):
            row = self.table.rowCount()
            self.table.insertRow(row)
            values = [
                rental["id"],
                rental["customer_name"],
                rental["phone"],
                rental["tool_name"],
                rental["quantity"],
                rental["rent_date"],
                rental["return_date"],
            ]
            for col, value in enumerate(values):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))
        self.table.hideColumn(0)

    def selected_rental_id(self):
        items = self.table.selectedItems()
        if not items:
            QMessageBox.information(
                self,
                tr(self.language, "select_rental"),
                tr(self.language, "select_rental_first"),
            )
            return None
        return int(self.table.item(items[0].row(), 0).text())

    def return_tool(self):
        rental_id = self.selected_rental_id()
        if rental_id is None:
            return
        row = self.table.selectedItems()[0].row()
        default_date = QDate.fromString(self.table.item(row, 6).text(), "yyyy-MM-dd")
        if not default_date.isValid():
            default_date = today_qdate()
        dialog = ReturnDateDialog(self, default_date, self.language)
        if dialog.exec() != QDialog.Accepted:
            return
        answer = QMessageBox.question(
            self,
            tr(self.language, "return_tool"),
            tr(self.language, "return_confirm"),
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        try:
            rental = self.db.return_rental(rental_id, dialog.selected_date())
            QMessageBox.information(
                self,
                tr(self.language, "returned"),
                f"{tr(self.language, 'rental_returned')}\n{tr(self.language, 'days')}: {rental['days']}\n{tr(self.language, 'amount')}: {money(rental['amount'])}",
            )
            self.refresh()
            self.data_changed.emit()
        except ValueError as exc:
            QMessageBox.warning(self, tr(self.language, "cannot_return"), str(exc))

    def invoice_data(self, rental_id):
        rental = self.db.rental_by_id(rental_id)
        if not rental:
            return None
        rate = self.db.tool_rate(rental["tool_name"])
        if rental["returned"]:
            days = rental["days"] or 1
            amount = rental["amount"] or 0
            return_date = rental["actual_return_date"] or rental["return_date"]
            if days and rental["quantity"]:
                rate = amount / (days * rental["quantity"])
        else:
            return_date = rental["return_date"]
            days = rental_days(rental["rent_date"], rental["return_date"])
            amount = days * rental["quantity"] * rate
        return {
            "bill_no": rental["id"],
            "customer_name": rental["customer_name"],
            "phone": rental["phone"],
            "tool_name": rental["tool_name"],
            "quantity": rental["quantity"],
            "rent_date": rental["rent_date"],
            "return_date": return_date,
            "days": days,
            "rate_per_day": rate,
            "amount": amount,
        }

    def print_selected(self):
        rental_id = self.selected_rental_id()
        if rental_id is not None:
            print_invoice(self, self.invoice_data(rental_id))

    def save_selected_pdf(self):
        rental_id = self.selected_rental_id()
        if rental_id is not None:
            save_invoice_pdf(self, self.invoice_data(rental_id))
