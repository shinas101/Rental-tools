from datetime import datetime

from PySide6.QtCore import QDate
from PySide6.QtGui import QPalette, QColor, QTextDocument
from PySide6.QtPrintSupport import QPrintDialog, QPrintPreviewWidget, QPrinter
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QStyle,
    QVBoxLayout,
    QWidget,
)


TRANSLATIONS = {
    "en": {
        "app_name": "ABC Rental Shop",
        "dashboard": "Dashboard",
        "tools": "Tools",
        "rent_tool": "Rent Tool",
        "active_rentals": "Active Rentals",
        "bills": "Bills",
        "total_tools": "Total Tools",
        "available_tools": "Available Tools",
        "active_rentals_count": "Active Rentals",
        "all_tools": "All Tools",
        "select_tool_hint": "Select a tool to see who rented it.",
        "tool_name": "Tool Name",
        "available_qty": "Available Quantity",
        "rate_per_day": "Rate Per Day",
        "add_tool": "Add Tool",
        "edit_tool": "Edit Tool",
        "delete_tool": "Delete Tool",
        "clear": "Clear",
        "missing_tool_name": "Missing Tool Name",
        "enter_tool_name": "Enter a tool name.",
        "duplicate_tool": "Duplicate Tool",
        "tool_exists": "A tool with this name already exists.",
        "select_tool": "Select Tool",
        "select_tool_edit": "Select a tool to edit.",
        "select_tool_delete": "Select a tool to delete.",
        "delete_selected_tool": "Delete the selected tool?",
        "cannot_delete": "Cannot Delete",
        "tool_has_active_rentals": "This tool has active rentals and cannot be deleted.",
        "customer_name": "Customer Name",
        "phone_number": "Phone Number",
        "tool": "Tool",
        "quantity": "Quantity",
        "rent_date": "Rent Date",
        "expected_return_date": "Expected Return Date",
        "missing_customer": "Missing Customer",
        "enter_customer_name": "Enter customer name.",
        "missing_phone": "Missing Phone",
        "enter_phone_number": "Enter phone number.",
        "no_tool_available": "No Tool Available",
        "add_available_tool_first": "Add an available tool first.",
        "invalid_date": "Invalid Date",
        "return_before_rent": "Expected return date cannot be before rent date.",
        "rented": "Rented",
        "tool_rented_successfully": "Tool rented successfully.",
        "cannot_rent": "Cannot Rent",
        "active_rentals_search": "Search by customer name or phone number",
        "return_tool": "Return Tool",
        "print_bill": "Print Bill",
        "save_pdf": "Save Bill as PDF",
        "select_rental": "Select Rental",
        "select_rental_first": "Select a rental first.",
        "return_confirm": "Return the selected tool and calculate the bill?",
        "returned": "Returned",
        "status": "Status",
        "status_active": "Active",
        "status_returned": "Returned",
        "rental_returned": "Rental returned.",
        "days": "Days",
        "amount": "Amount",
        "cannot_return": "Cannot Return",
        "bills_search": "Search previous bills by customer name or phone number",
        "actual_return_date": "Actual Return Date",
        "return_date": "Return Date",
        "update_return_date": "Update Return Date",
        "reprint_bill": "Reprint Bill",
        "print_preview": "Print Preview",
        "print_now": "Print",
        "close": "Close",
        "mark_not_returned": "Mark as Not Returned",
        "select_bill": "Select Bill",
        "select_bill_first": "Select a bill first.",
        "move_back_active": "Move this bill back to active rentals?",
        "updated": "Updated",
        "rental_marked_not_returned": "Rental marked as not returned.",
        "cannot_update": "Cannot Update",
        "return_date_updated": "Return date updated and bill recalculated.",
        "language": "Language",
        "theme": "Theme",
        "dark": "Dark",
        "light": "Light",
        "english": "English",
        "malayalam": "Malayalam",
    },
    "ml": {
        "app_name": "എബി സി റെന്റൽ ഷോപ്പ്",
        "dashboard": "ഡാഷ്ബോർഡ്",
        "tools": "ഉപകരണങ്ങൾ",
        "rent_tool": "ഉപകരണം വാടകയ്ക്ക്",
        "active_rentals": "സജീവ വാടകകൾ",
        "bills": "ബില്ലുകൾ",
        "total_tools": "ആകെ ഉപകരണങ്ങൾ",
        "available_tools": "ലഭ്യമായ ഉപകരണങ്ങൾ",
        "active_rentals_count": "സജീവ വാടകകൾ",
        "all_tools": "എല്ലാ ഉപകരണങ്ങളും",
        "select_tool_hint": "ആരാണ് വാടകയ്ക്ക് എടുത്തതെന്ന് കാണാൻ ഒരു ഉപകരണം തിരഞ്ഞെടുക്കുക.",
        "tool_name": "ഉപകരണത്തിന്റെ പേര്",
        "available_qty": "ലഭ്യമായ എണ്ണം",
        "rate_per_day": "ഒരു ദിവസത്തിനുള്ള നിരക്ക്",
        "add_tool": "ഉപകരണം ചേർക്കുക",
        "edit_tool": "ഉപകരണം തിരുത്തുക",
        "delete_tool": "ഉപകരണം നീക്കംചെയ്യുക",
        "clear": "വെടിപ്പാക്കുക",
        "missing_tool_name": "ഉപകരണത്തിന്റെ പേര് ആവശ്യമാണ്",
        "enter_tool_name": "ഉപകരണത്തിന്റെ പേര് നൽകുക.",
        "duplicate_tool": "ഒരേ പേര്",
        "tool_exists": "ഈ പേരിൽ ഒരു ഉപകരണം ഇതിനകം ഉണ്ട്.",
        "select_tool": "ഉപകരണം തിരഞ്ഞെടുക്കുക",
        "select_tool_edit": "തിരുത്താൻ ഒരു ഉപകരണം തിരഞ്ഞെടുക്കുക.",
        "select_tool_delete": "നീക്കംചെയ്യാൻ ഒരു ഉപകരണം തിരഞ്ഞെടുക്കുക.",
        "delete_selected_tool": "തിരഞ്ഞെടുത്ത ഉപകരണം നീക്കംചെയ്യണോ?",
        "cannot_delete": "നീക്കംചെയ്യാൻ കഴിയില്ല",
        "tool_has_active_rentals": "ഈ ഉപകരണത്തിന് സജീവ വാടകകൾ ഉള്ളതിനാൽ നീക്കംചെയ്യാൻ കഴിയില്ല.",
        "customer_name": "ഉപഭോക്താവിന്റെ പേര്",
        "phone_number": "ഫോൺ നമ്പർ",
        "tool": "ഉപകരണം",
        "quantity": "എണ്ണം",
        "rent_date": "വാടക തീയതി",
        "expected_return_date": "പ്രതീക്ഷിക്കുന്ന മടക്ക തീയതി",
        "missing_customer": "ഉപഭോക്താവ് ഇല്ല",
        "enter_customer_name": "ഉപഭോക്താവിന്റെ പേര് നൽകുക.",
        "missing_phone": "ഫോൺ ഇല്ല",
        "enter_phone_number": "ഫോൺ നമ്പർ നൽകുക.",
        "no_tool_available": "ലഭ്യമായ ഉപകരണം ഇല്ല",
        "add_available_tool_first": "മുമ്പ് ലഭ്യമായ ഒരു ഉപകരണം ചേർക്കുക.",
        "invalid_date": "തെറ്റായ തീയതി",
        "return_before_rent": "പ്രതീക്ഷിക്കുന്ന മടക്ക തീയതി വാടക തീയതിക്ക് മുമ്പാകരുത്.",
        "rented": "വാടകയ്ക്ക് നൽകി",
        "tool_rented_successfully": "ഉപകരണം വിജയകരമായി വാടകയ്ക്ക് നൽകി.",
        "cannot_rent": "വാടകയ്ക്ക് നൽകാൻ കഴിയില്ല",
        "active_rentals_search": "ഉപഭോക്താവിന്റെ പേര് അല്ലെങ്കിൽ ഫോൺ നമ്പർ ഉപയോഗിച്ച് തിരയുക",
        "return_tool": "ഉപകരണം മടക്കുക",
        "print_bill": "ബിൽ പ്രിന്റ് ചെയ്യുക",
        "save_pdf": "ബിൽ PDF ആയി സേവ് ചെയ്യുക",
        "select_rental": "വാടക തിരഞ്ഞെടുക്കുക",
        "select_rental_first": "ആദ്യം ഒരു വാടക തിരഞ്ഞെടുക്കുക.",
        "return_confirm": "തിരഞ്ഞെടുത്ത ഉപകരണം മടക്കി ബിൽ കണക്കാക്കണോ?",
        "returned": "മടക്കിയിരിക്കുന്നു",
        "status": "സ്ഥിതി",
        "status_active": "സജീവം",
        "status_returned": "മടക്കിയത്",
        "rental_returned": "വാടക മടക്കിയിരിക്കുന്നു.",
        "days": "ദിവസങ്ങൾ",
        "amount": "തുക",
        "cannot_return": "മടക്കാൻ കഴിയില്ല",
        "bills_search": "ഉപഭോക്താവിന്റെ പേര് അല്ലെങ്കിൽ ഫോൺ നമ്പർ ഉപയോഗിച്ച് പഴയ ബില്ലുകൾ തിരയുക",
        "actual_return_date": "യഥാർത്ഥ മടക്ക തീയതി",
        "return_date": "മടക്ക തീയതി",
        "update_return_date": "മടക്ക തീയതി പുതുക്കുക",
        "reprint_bill": "ബിൽ വീണ്ടും പ്രിന്റ് ചെയ്യുക",
        "mark_not_returned": "മടക്കിയിട്ടില്ല എന്ന് മാറ്റുക",
        "select_bill": "ബിൽ തിരഞ്ഞെടുക്കുക",
        "select_bill_first": "ആദ്യം ഒരു ബിൽ തിരഞ്ഞെടുക്കുക.",
        "move_back_active": "ഈ ബിൽ വീണ്ടും സജീവ വാടകകളിലേക്ക് മാറ്റണോ?",
        "updated": "പുതുക്കി",
        "rental_marked_not_returned": "വാടക മടക്കിയിട്ടില്ല എന്ന് മാറ്റി.",
        "cannot_update": "പുതുക്കാൻ കഴിയില്ല",
        "return_date_updated": "മടക്ക തീയതി പുതുക്കി, ബിൽ വീണ്ടും കണക്കാക്കി.",
        "language": "ഭാഷ",
        "theme": "തീം",
        "dark": "ഡാർക്ക്",
        "light": "ലൈറ്റ്",
        "english": "ഇംഗ്ലീഷ്",
        "malayalam": "മലയാളം",
    },
}


def tr(lang, key):
    return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, TRANSLATIONS["en"].get(key, key))


def today_qdate():
    return QDate.currentDate()


def iso_from_qdate(qdate):
    return qdate.toString("yyyy-MM-dd")


def money(value):
    return f"{float(value or 0):.2f}"


def rental_days(start_date, end_date):
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()
    return max(1, (end - start).days)


def apply_theme(app, theme):
    app.setStyle("Fusion")
    palette = QPalette()
    if theme == "light":
        palette.setColor(QPalette.Window, QColor(244, 246, 249))
        palette.setColor(QPalette.WindowText, QColor(29, 36, 48))
        palette.setColor(QPalette.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.AlternateBase, QColor(236, 240, 245))
        palette.setColor(QPalette.ToolTipBase, QColor(29, 36, 48))
        palette.setColor(QPalette.ToolTipText, QColor(29, 36, 48))
        palette.setColor(QPalette.Text, QColor(29, 36, 48))
        palette.setColor(QPalette.Button, QColor(232, 236, 241))
        palette.setColor(QPalette.ButtonText, QColor(29, 36, 48))
        palette.setColor(QPalette.BrightText, QColor(180, 28, 28))
        palette.setColor(QPalette.Highlight, QColor(44, 123, 229))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    else:
        palette.setColor(QPalette.Window, QColor(31, 35, 43))
        palette.setColor(QPalette.WindowText, QColor(238, 242, 247))
        palette.setColor(QPalette.Base, QColor(23, 27, 34))
        palette.setColor(QPalette.AlternateBase, QColor(38, 44, 54))
        palette.setColor(QPalette.ToolTipBase, QColor(238, 242, 247))
        palette.setColor(QPalette.ToolTipText, QColor(238, 242, 247))
        palette.setColor(QPalette.Text, QColor(238, 242, 247))
        palette.setColor(QPalette.Button, QColor(43, 49, 60))
        palette.setColor(QPalette.ButtonText, QColor(238, 242, 247))
        palette.setColor(QPalette.BrightText, QColor(255, 82, 82))
        palette.setColor(QPalette.Highlight, QColor(44, 123, 229))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    app.setPalette(palette)


def apply_dark_mode(app):
    apply_theme(app, "dark")


def app_stylesheet(theme="dark"):
    if theme == "light":
        return """
        QWidget {
            font-family: "Segoe UI Variable Text", "Segoe UI", Arial;
            font-size: 10.5pt;
            letter-spacing: 0;
        }
        QMainWindow, QWidget#page {
            background: #f5f7fb;
            color: #1d2430;
        }
        QFrame#sidebar {
            background: #eff3f8;
            border-right: 1px solid #d4dbe5;
        }
        QFrame#topbar {
            background: #ffffff;
            border-bottom: 1px solid #d4dbe5;
        }
        QPushButton {
            background: #eef2f7;
            border: 1px solid #d6dee8;
            border-radius: 8px;
            padding: 9px 12px;
            color: #1d2430;
            min-height: 18px;
        }
        QPushButton:hover {
            background: #e4ebf4;
        }
        QPushButton:pressed {
            background: #d7e0eb;
        }
        QPushButton:checked {
            background: #f5f7fb;
            border-color: #f5f7fb;
            color: white;
        }
        QPushButton#danger {
            background: #fde8ea;
            border-color: #efb6bd;
            color: #9f1d2f;
        }
        QPushButton#primary {
            background: #2563eb;
            border-color: #2563eb;
            color: white;
        }
        QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QDateEdit {
            background: white;
            border: 1px solid #d5dde8;
            border-radius: 8px;
            padding: 8px 10px;
            color: #1d2430;
        }
        QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus, QDateEdit:focus {
            border: 1px solid #2563eb;
        }
        QComboBox::drop-down, QDateEdit::drop-down {
            border: 0;
            width: 22px;
        }
        QComboBox QAbstractItemView {
            background: white;
            border: 1px solid #d5dde8;
            selection-background-color: #dbeafe;
            selection-color: #1d2430;
            outline: 0;
        }
        QTableWidget {
            background: white;
            alternate-background-color: #f7f9fc;
            gridline-color: #e1e7ef;
            border: 1px solid #d7dfe8;
            border-radius: 8px;
            selection-background-color: #dbeafe;
            selection-color: #1d2430;
        }
        QHeaderView::section {
            background: #f1f5f9;
            color: #1d2430;
            border: 0;
            padding: 10px 8px;
            font-weight: 600;
        }
        QLabel#title {
            font-size: 20pt;
            font-weight: 700;
        }
        QLabel#cardNumber {
            font-size: 26pt;
            font-weight: 800;
        }
        QLabel#muted {
            color: #5b6574;
        }
        QLabel#previewTitle {
            font-size: 16pt;
            font-weight: 700;
            color: #101828;
        }
        QLabel#previewSubTitle {
            color: #5b6574;
        }
        QLineEdit::placeholder {
            color: #748094;
        }
        QFrame#card {
            background: #ffffff;
            border: 1px solid #d8e0ea;
            border-radius: 10px;
        }
        QFrame#topbar QLabel {
            color: #1d2430;
        }
        QFrame#sidebar QPushButton[nav="true"] {
            text-align: left;
            padding-left: 14px;
            padding-right: 14px;
            min-height: 44px;
            font-weight: 600;
        }
        QFrame#sidebar QPushButton[nav="true"]:checked {
            color: #ffffff;
        }
        QToolTip {
            background: #111827;
            color: white;
            border: none;
            padding: 6px 8px;
        }
        """
    return """
        QWidget {
            font-family: "Segoe UI Variable Text", "Segoe UI", Arial;
            font-size: 10.5pt;
            letter-spacing: 0;
        }
        QMainWindow, QWidget#page {
            background: #1f2430;
            color: #ecf0f6;
        }
        QFrame#sidebar {
            background: #171c25;
            border-right: 1px solid #2f3948;
        }
        QFrame#topbar {
            background: #202735;
            border-bottom: 1px solid #2f3948;
        }
        QPushButton {
            background: #263140;
            border: 1px solid #364354;
            border-radius: 8px;
            padding: 9px 12px;
            min-height: 18px;
        }
        QPushButton:hover {
            background: #2e3a4d;
        }
        QPushButton:pressed {
            background: #223041;
        }
        QPushButton:checked {
            background: #2563eb;
            border-color: #2563eb;
        }
        QPushButton#danger {
            background: #542e35;
            border-color: #7a4049;
            color: #ffdfe3;
        }
        QPushButton#primary {
            background: #2563eb;
            border-color: #2563eb;
            color: white;
        }
        QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QDateEdit {
            background: #171c25;
            border: 1px solid #364354;
            border-radius: 8px;
            padding: 8px 10px;
            color: #eef2f7;
        }
        QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus, QDateEdit:focus {
            border: 1px solid #5b8cff;
        }
        QComboBox::drop-down, QDateEdit::drop-down {
            border: 0;
            width: 22px;
        }
        QComboBox QAbstractItemView {
            background: #171c25;
            border: 1px solid #364354;
            selection-background-color: #244f9f;
            selection-color: #ffffff;
            outline: 0;
        }
        QTableWidget {
            background: #171c25;
            alternate-background-color: #202632;
            gridline-color: #2f3948;
            border: 1px solid #2f3948;
            border-radius: 8px;
            selection-background-color: #244f9f;
            selection-color: #ffffff;
        }
        QHeaderView::section {
            background: #232c3a;
            color: #eef2f7;
            border: 0;
            padding: 10px 8px;
            font-weight: 600;
        }
        QLabel#title {
            font-size: 20pt;
            font-weight: 700;
        }
        QLabel#cardNumber {
            font-size: 26pt;
            font-weight: 800;
        }
        QLabel#muted {
            color: #aab4c3;
        }
        QLabel#previewTitle {
            font-size: 16pt;
            font-weight: 700;
            color: #f5f7fb;
        }
        QLabel#previewSubTitle {
            color: #aab4c3;
        }
        QFrame#sidebar QPushButton[nav="true"] {
            text-align: left;
            padding-left: 14px;
            padding-right: 14px;
            min-height: 44px;
            font-weight: 600;
        }
        QFrame#sidebar QPushButton[nav="true"]:checked {
            color: #ffffff;
        }
        QFrame#card {
            background: #212936;
            border: 1px solid #303b4b;
            border-radius: 10px;
        }
        QFrame#topbar QLabel {
            color: #eef2f7;
        }
        QToolTip {
            background: #0f1724;
            color: white;
            border: none;
            padding: 6px 8px;
        }
    """


def invoice_html(data):
    return f"""
    <html>
    <head>
        <style>
            * {{ box-sizing: border-box; }}
            body {{
                font-family: "Segoe UI", Arial, sans-serif;
                font-size: 11.5pt;
                color: #101828;
                margin: 0;
                padding: 24px;
                background: #f7f8fb;
            }}
            .bill {{
                width: 100%;
                max-width: 680px;
                margin: 0 auto;
                background: #ffffff;
                border: 1px solid #d9e0ea;
                border-radius: 14px;
                padding: 28px;
            }}
            .header {{
                display: flex;
                justify-content: space-between;
                align-items: flex-start;
                gap: 16px;
                margin-bottom: 18px;
            }}
            .brand h1 {{
                font-size: 21pt;
                line-height: 1.05;
                margin: 0;
                letter-spacing: 0.2px;
            }}
            .brand .sub {{
                margin-top: 4px;
                color: #667085;
                font-size: 10pt;
            }}
            .meta {{
                text-align: right;
                color: #475467;
                font-size: 10pt;
                line-height: 1.45;
            }}
            .titlebar {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 14px 16px;
                background: #f2f6fc;
                border: 1px solid #dbe3ef;
                border-radius: 10px;
                margin: 18px 0;
            }}
            .titlebar .label {{
                color: #667085;
                font-size: 9pt;
                text-transform: uppercase;
                letter-spacing: 0.12em;
            }}
            .titlebar .value {{
                font-size: 14pt;
                font-weight: 700;
                color: #1d2939;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 8px;
            }}
            tr {{
                border-bottom: 1px solid #eaecf0;
            }}
            td {{
                padding: 10px 0;
                vertical-align: top;
            }}
            td:first-child {{
                color: #667085;
                width: 48%;
                padding-right: 18px;
            }}
            td:last-child {{
                text-align: right;
                font-weight: 600;
                color: #101828;
            }}
            .total-row td {{
                padding-top: 16px;
                font-size: 12pt;
                font-weight: 800;
                color: #0f172a;
                border-top: 2px solid #d9e0ea;
            }}
            .footer {{
                margin-top: 18px;
                text-align: center;
                color: #475467;
                font-size: 10pt;
            }}
        </style>
    </head>
    <body>
        <div class="bill">
            <div class="header">
                <div class="brand">
                    <h1>ABC RENTAL SHOP</h1>
                    <div class="sub">Phone: 9876543210</div>
                </div>
                <div class="meta">
                    Bill No<br><strong>{data["bill_no"]}</strong>
                </div>
            </div>
            <div class="titlebar">
                <div>
                    <div class="label">Invoice</div>
                    <div class="value">{data["customer_name"]}</div>
                </div>
                <div class="meta">
                    {data["tool_name"]}<br>
                    Qty {data["quantity"]}
                </div>
            </div>
            <table>
                <tr><td>Customer Name</td><td>{data["customer_name"]}</td></tr>
                <tr><td>Phone Number</td><td>{data["phone"]}</td></tr>
                <tr><td>Tool Name</td><td>{data["tool_name"]}</td></tr>
                <tr><td>Quantity</td><td>{data["quantity"]}</td></tr>
                <tr><td>Rent Date</td><td>{data["rent_date"]}</td></tr>
                <tr><td>Return Date</td><td>{data["return_date"]}</td></tr>
                <tr><td>Total Days</td><td>{data["days"]}</td></tr>
                <tr><td>Rate Per Day</td><td>{money(data["rate_per_day"])}</td></tr>
                <tr class="total-row"><td>Total Amount</td><td>{money(data["amount"])}</td></tr>
            </table>
            <div class="footer">Thank you for choosing ABC Rental Shop.</div>
        </div>
    </body>
    </html>
    """


class InvoicePreviewDialog(QDialog):
    def __init__(self, parent, data):
        super().__init__(parent)
        self.data = data
        self.language = getattr(parent, "language", "en")
        self.printer = QPrinter()
        self.setModal(True)
        self._build_ui()

    def _build_ui(self):
        self.setWindowTitle(tr(self.language, "print_preview"))
        self.resize(920, 920)

        layout = QVBoxLayout(self)
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(10)

        title_box = QWidget()
        title_layout = QVBoxLayout(title_box)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(2)

        self.title_label = QLabel("ABC RENTAL SHOP")
        self.title_label.setObjectName("previewTitle")
        self.subtitle_label = QLabel(f"Bill No {self.data['bill_no']}")
        self.subtitle_label.setObjectName("previewSubTitle")
        title_layout.addWidget(self.title_label)
        title_layout.addWidget(self.subtitle_label)
        header_layout.addWidget(title_box)
        header_layout.addStretch()

        layout.addWidget(header)

        self.preview = QPrintPreviewWidget(self.printer, self)
        self.preview.paintRequested.connect(self.render_preview)
        layout.addWidget(self.preview, 1)

        buttons = QHBoxLayout()
        self.print_btn = QPushButton(tr(self.language, "print_now"))
        self.save_btn = QPushButton(tr(self.language, "save_pdf"))
        self.close_btn = QPushButton(tr(self.language, "close"))
        self.print_btn.setIcon(self.style().standardIcon(QStyle.SP_FileIcon))
        self.save_btn.setIcon(self.style().standardIcon(QStyle.SP_DialogSaveButton))
        self.close_btn.setIcon(self.style().standardIcon(QStyle.SP_DialogCancelButton))
        buttons.addWidget(self.print_btn)
        buttons.addWidget(self.save_btn)
        buttons.addStretch()
        buttons.addWidget(self.close_btn)
        layout.addLayout(buttons)

        self.print_btn.clicked.connect(self.print_invoice)
        self.save_btn.clicked.connect(self.save_pdf)
        self.close_btn.clicked.connect(self.reject)
        self.preview.updatePreview()

    def render_preview(self, printer):
        document = QTextDocument()
        document.setHtml(invoice_html(self.data))
        document.print_(printer)

    def print_invoice(self):
        printer = QPrinter()
        dialog = QPrintDialog(printer, self)
        if dialog.exec() == QDialog.Accepted:
            self.render_preview(printer)

    def save_pdf(self):
        save_invoice_pdf(self, self.data)


def print_invoice(parent, data):
    dialog = InvoicePreviewDialog(parent, data)
    dialog.exec()


def save_invoice_pdf(parent, data):
    filename, _ = QFileDialog.getSaveFileName(
        parent,
        "Save Bill as PDF",
        f"bill_{data['bill_no']}.pdf",
        "PDF Files (*.pdf)",
    )
    if not filename:
        return
    if not filename.lower().endswith(".pdf"):
        filename += ".pdf"

    printer = QPrinter()
    pdf_format = getattr(QPrinter, "PdfFormat", None)
    if pdf_format is None:
        pdf_format = QPrinter.OutputFormat.PdfFormat
    printer.setOutputFormat(pdf_format)
    printer.setOutputFileName(filename)
    document = QTextDocument()
    document.setHtml(invoice_html(data))
    document.print_(printer)
    QMessageBox.information(parent, "Saved", f"Bill saved to:\n{filename}")
