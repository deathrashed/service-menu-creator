"""QuickView-inspired styling for the PyQt6 service-menu editor.

The palette is adapted from the QuickView QuickLook settings appearance. Widgets
remain native Qt widgets so keyboard and assistive technology support is retained.
"""
from pathlib import Path
from PyQt6.QtGui import QColor, QPalette

COLORS = {
    'background': '#1c1c1c',
    'sidebar': '#242424',
    'surface': '#2c2c2c',
    'input': '#292929',
    'border': '#3b3b3b',
    'text': '#ebebeb',
    'bright': '#f5f5f5',
    'muted': '#b5b5b5',
    'disabled': '#8a8a8a',
    'hover': '#505050',
    'selection': '#3b3b3b',
    'accent': '#febb02',
    'accent_text': '#1e1e1e',
}

STYLE = """
QMainWindow, QDialog, QWidget#page { background: #1c1c1c; color: #ebebeb; }
QFrame#sidebar, QWidget#sidebar { background: #242424; border-right: 1px solid #3b3b3b; }
QFrame#header { background: #1c1c1c; border-bottom: 1px solid #3b3b3b; }
QFrame#footer { background: #242424; border-top: 1px solid #3b3b3b; }
QLabel, QCheckBox, QRadioButton { color: #ebebeb; background: transparent; }
QLabel#title, QLabel#heading { color: #f5f5f5; font-weight: 600; }
QLabel#section { color: #f5f5f5; font-weight: 600; }
QLabel#note, QLabel#pending { color: #b5b5b5; }
QLabel#status { color: #dedede; }
QFrame#rule { background: #3b3b3b; }
QListWidget, QTreeWidget, QPlainTextEdit, QTextEdit {
    background: #242424; color: #ebebeb; border: 1px solid #3b3b3b;
    border-radius: 6px; selection-background-color: #3b3b3b; selection-color: #f5f5f5;
    alternate-background-color: #292929;
}
QListWidget::item, QTreeWidget::item { padding: 3px 7px; border: 1px solid transparent; border-radius: 4px; }
QListWidget::item:hover, QTreeWidget::item:hover { background: #303030; }
QListWidget::item:selected, QTreeWidget::item:selected { background: #3b3b3b; color: #f5f5f5; }
QListWidget:focus::item:selected, QTreeWidget:focus::item:selected { border-color: #b5b5b5; }
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background: #292929; color: #ebebeb; border: 1px solid #3b3b3b; border-radius: 6px;
    padding: 3px 7px; min-height: 22px; selection-background-color: #3b3b3b; selection-color: #f5f5f5;
}
QLineEdit:hover, QComboBox:hover, QSpinBox:hover { border-color: #757575; }
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QPlainTextEdit:focus, QTextEdit:focus {
    border-color: #febb02;
}
QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled, QPlainTextEdit:disabled {
    color: #8a8a8a; background: #242424;
}
QComboBox::drop-down { border: none; background: transparent; width: 24px; }
QComboBox::down-arrow { image: url("__ICON_DIR__/chevron-down.svg"); width: 16px; height: 16px; }
QComboBox QAbstractItemView {
    background: #2c2c2c; color: #ebebeb; border: 1px solid #3b3b3b;
    selection-background-color: #3b3b3b; selection-color: #f5f5f5;
}
QPushButton {
    background: #3b3b3b; color: #ebebeb; border: 1px solid transparent; border-radius: 6px;
    min-height: 22px; padding: 3px 10px;
}
QPushButton:enabled:hover { background: #505050; color: #f5f5f5; }
QPushButton:focus { border-color: #febb02; }
QPushButton:pressed { border-color: #f5f5f5; }
QPushButton:disabled { color: #8a8a8a; background: #303030; }
QPushButton#primary { background: #febb02; color: #1e1e1e; font-weight: 600; min-width: 60px; }
QPushButton#primary:hover { background: #febb02; border-color: #f5f5f5; }
QPushButton#primary:focus { border-color: #f5f5f5; }
QPushButton#primary:pressed { background: #1e1e1e; color: #febb02; border-color: #febb02; }
QPushButton#primary:disabled { background: #5a4e2d; color: #b5b5b5; }
QFrame#choices { background: #292929; border: 1px solid #3b3b3b; border-radius: 6px; }
QFrame#choices QRadioButton { background: transparent; color: #d4d4d4; padding: 4px 9px; border: 1px solid transparent; border-radius: 4px; }
QFrame#choices QRadioButton::indicator { width: 0; height: 0; border: none; }
QFrame#choices QRadioButton:checked { background: #3b3b3b; color: #f5f5f5; }
QFrame#choices QRadioButton:focus { border-color: #febb02; }
QCheckBox, QRadioButton { spacing: 7px; padding: 3px; border: 1px solid transparent; border-radius: 4px; }
QCheckBox:hover, QRadioButton:hover { background: #303030; }
QCheckBox:focus, QRadioButton:focus { border-color: #febb02; }
QCheckBox:disabled, QRadioButton:disabled { color: #8a8a8a; }
QCheckBox::indicator, QRadioButton::indicator {
    width: 14px; height: 14px; border: 1px solid #a3a3a3; background: #292929;
}
QCheckBox::indicator { border-radius: 3px; }
QRadioButton::indicator { border-radius: 7px; }
QCheckBox::indicator:checked, QRadioButton::indicator:checked {
    background: #febb02; border: 4px solid #3b3b3b; width: 8px; height: 8px;
}
QCheckBox::indicator:disabled, QRadioButton::indicator:disabled { border-color: #5b5b5b; }
QTabWidget::pane { border: 1px solid #3b3b3b; border-radius: 6px; background: #1c1c1c; }
QTabBar::tab { background: #292929; color: #bdbdbd; border: 1px solid #3b3b3b;
    padding: 5px 12px; margin-right: 2px; border-top-left-radius: 6px; border-top-right-radius: 6px; }
QTabBar::tab:selected { background: #3b3b3b; color: #f5f5f5; }
QTabBar::tab:hover:!selected { background: #303030; color: #ebebeb; }
QTabBar::tab:focus { border-color: #febb02; }
QGroupBox { border: 1px solid #3b3b3b; border-radius: 6px; margin-top: 8px; padding-top: 10px; }
QGroupBox::title { color: #f5f5f5; subcontrol-origin: margin; left: 8px; padding: 0 4px; }
QScrollArea { background: #1c1c1c; border: 1px solid transparent; }
QScrollArea:focus { border-color: #b5b5b5; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 0; border: none; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 0; border: none; }
QScrollBar::handle:vertical { background: #757575; border-radius: 3px; min-height: 32px; margin: 2px; }
QScrollBar::handle:horizontal { background: #757575; border-radius: 3px; min-width: 32px; margin: 2px; }
QScrollBar::handle:hover { background: #a3a3a3; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; border: none; }
QScrollBar::add-page, QScrollBar::sub-page, QAbstractScrollArea::corner { background: transparent; }
QMenu, QToolTip { background: #2c2c2c; color: #ebebeb; border: 1px solid #3b3b3b; }
QMenu::item { padding: 4px 18px; }
QMenu::item:selected { background: #3b3b3b; }
"""


def apply_theme(app):
    """Apply the QuickView-inspired palette and controls to one QApplication."""
    palette = QPalette()
    for role, color in (
        (QPalette.ColorRole.Window, COLORS['background']),
        (QPalette.ColorRole.WindowText, COLORS['text']),
        (QPalette.ColorRole.Base, COLORS['input']),
        (QPalette.ColorRole.AlternateBase, COLORS['sidebar']),
        (QPalette.ColorRole.ToolTipBase, COLORS['surface']),
        (QPalette.ColorRole.ToolTipText, COLORS['text']),
        (QPalette.ColorRole.Text, COLORS['text']),
        (QPalette.ColorRole.Button, COLORS['border']),
        (QPalette.ColorRole.ButtonText, COLORS['text']),
        (QPalette.ColorRole.BrightText, COLORS['bright']),
        (QPalette.ColorRole.Highlight, COLORS['selection']),
        (QPalette.ColorRole.HighlightedText, COLORS['bright']),
        (QPalette.ColorRole.Link, COLORS['accent']),
    ):
        palette.setColor(role, QColor(color))
    for role in (QPalette.ColorRole.Text, QPalette.ColorRole.WindowText,
                 QPalette.ColorRole.ButtonText, QPalette.ColorRole.HighlightedText):
        palette.setColor(QPalette.ColorGroup.Disabled, role, QColor(COLORS['disabled']))
    app.setPalette(palette)
    app.setStyleSheet(STYLE.replace('__ICON_DIR__', Path(__file__).resolve().parent.as_posix()))
    return palette
