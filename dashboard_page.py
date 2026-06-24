from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from utils import money, tr


class ClickableCard(QFrame):
    clicked = Signal()

    def mousePressEvent(self, event):
        self.clicked.emit()
        super().mousePressEvent(event)


class DashboardPage(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.language = "en"
        self.setObjectName("page")
        self.total_label = QLabel("0")
        self.available_label = QLabel("0")
        self.active_label = QLabel("0")
        self.current_tool_label = QLabel()
        self._build_ui()
        self.retranslate_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)
        self.title_label = QLabel()
        self.title_label.setObjectName("title")
        layout.addWidget(self.title_label)

        cards = QHBoxLayout()
        self.total_card = self._card("", self.total_label, clickable=True)
        cards.addWidget(self.total_card)
        self.available_card = self._card("", self.available_label)
        self.active_card = self._card("", self.active_label)
        cards.addWidget(self.available_card)
        cards.addWidget(self.active_card)
        layout.addLayout(cards)

        self.tools_header = QLabel()
        self.tools_header.setObjectName("title")
        self.tools_header.setVisible(False)
        layout.addWidget(self.tools_header)

        self.tools_table = QTableWidget(0, 4)
        self.tools_table.setHorizontalHeaderLabels(
            ["ID", "Tool Name", "Available Qty", "Rate Per Day"]
        )
        self.tools_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tools_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.tools_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tools_table.setAlternatingRowColors(True)
        self.tools_table.setVisible(False)
        layout.addWidget(self.tools_table)

        self.current_tool_label.setObjectName("muted")
        self.current_tool_label.setVisible(False)
        layout.addWidget(self.current_tool_label)

        self.rentals_table = QTableWidget(0, 7)
        self.rentals_table.setHorizontalHeaderLabels(
            [
                "Customer Name",
                "Phone Number",
                "Quantity",
                "Rent Date",
                "Return Date",
                "Status",
                "Amount",
            ]
        )
        self.rentals_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.rentals_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.rentals_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.rentals_table.setAlternatingRowColors(True)
        self.rentals_table.setVisible(False)
        layout.addWidget(self.rentals_table)
        layout.addStretch()

        self.total_card.clicked.connect(self.show_tools)
        self.tools_table.itemSelectionChanged.connect(self.show_selected_tool_rentals)

    def set_language(self, language):
        self.language = language
        self.retranslate_ui()

    def retranslate_ui(self):
        self.title_label.setText(tr(self.language, "dashboard"))
        self.tools_header.setText(tr(self.language, "all_tools"))
        self.current_tool_label.setText(tr(self.language, "select_tool_hint"))
        self._set_card_label(self.total_card, tr(self.language, "total_tools"))
        self._set_card_label(self.available_card, tr(self.language, "available_tools"))
        self._set_card_label(self.active_card, tr(self.language, "active_rentals_count"))
        self.tools_table.setHorizontalHeaderLabels(
            [
                "ID",
                tr(self.language, "tool_name"),
                tr(self.language, "available_qty"),
                tr(self.language, "rate_per_day"),
            ]
        )
        self.rentals_table.setHorizontalHeaderLabels(
            [
                tr(self.language, "customer_name"),
                tr(self.language, "phone_number"),
                tr(self.language, "quantity"),
                tr(self.language, "rent_date"),
                tr(self.language, "return_date"),
                tr(self.language, "status"),
                tr(self.language, "amount"),
            ]
        )

    def _card(self, label_text, number_label, clickable=False):
        frame = ClickableCard() if clickable else QFrame()
        frame.setObjectName("card")
        frame.setMinimumHeight(130)
        layout = QVBoxLayout(frame)
        label = QLabel(label_text)
        label.setAlignment(Qt.AlignCenter)
        number_label.setObjectName("cardNumber")
        number_label.setAlignment(Qt.AlignCenter)
        if clickable:
            label.setAttribute(Qt.WA_TransparentForMouseEvents, True)
            number_label.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        frame._label = label
        layout.addWidget(label)
        layout.addWidget(number_label)
        if clickable:
            frame.setCursor(Qt.PointingHandCursor)
        return frame

    def _set_card_label(self, card, text):
        if hasattr(card, "_label"):
            card._label.setText(text)

    def refresh(self):
        stats = self.db.dashboard_stats()
        self.total_label.setText(str(stats["total_tools"]))
        self.available_label.setText(str(stats["available_tools"]))
        self.active_label.setText(str(stats["active_rentals"]))
        if self.tools_table.isVisible():
            self.load_tools()

    def show_tools(self):
        self.tools_header.setVisible(True)
        self.tools_table.setVisible(True)
        self.current_tool_label.setVisible(True)
        self.rentals_table.setVisible(True)
        self.load_tools()

    def load_tools(self):
        self.tools_table.setRowCount(0)
        for row_data in self.db.all_tools():
            row = self.tools_table.rowCount()
            self.tools_table.insertRow(row)
            values = [
                row_data["id"],
                row_data["name"],
                row_data["available_qty"],
                money(row_data["rate_per_day"]),
            ]
            for col, value in enumerate(values):
                self.tools_table.setItem(row, col, QTableWidgetItem(str(value)))
        self.tools_table.hideColumn(0)
        if self.tools_table.rowCount() and not self.tools_table.selectedItems():
            self.tools_table.selectRow(0)
            self.show_selected_tool_rentals()

    def show_selected_tool_rentals(self):
        items = self.tools_table.selectedItems()
        if not items:
            return
        row = items[0].row()
        tool_name = self.tools_table.item(row, 1).text()
        available_qty = self.tools_table.item(row, 2).text()
        self.current_tool_label.setText(
            f"{tool_name} - {tr(self.language, 'available_qty')}: {available_qty}"
        )

        rentals = self.db.tool_rentals(tool_name)
        self.rentals_table.setRowCount(0)
        for rental in rentals:
            row_index = self.rentals_table.rowCount()
            self.rentals_table.insertRow(row_index)
            status = (
                tr(self.language, "status_returned")
                if rental["returned"]
                else tr(self.language, "status_active")
            )
            amount = money(rental["amount"]) if rental["amount"] is not None else "-"
            values = [
                rental["customer_name"],
                rental["phone"],
                rental["quantity"],
                rental["rent_date"],
                rental["actual_return_date"] or rental["return_date"],
                status,
                amount,
            ]
            for col, value in enumerate(values):
                self.rentals_table.setItem(
                    row_index, col, QTableWidgetItem(str(value))
                )
