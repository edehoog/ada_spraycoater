from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from PyQt5.QtWidgets import QMainWindow, QApplication
from PyQt5.QtGui import QPixmap
from pyqtgraph import GraphicsLayoutWidget, mkPen
from .line_edits import DoubleLineEdit, IntLineEdit
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
from src.tools.dicts_lists import cavro_units, zaber_length_units
import time
import os

from src.tools.dicts_lists import kelly_colours

class ControllerWidget(QMainWindow):
    """
    Widget for opening a window and prompting for multi_line spray params.
    """
    def __init__(self, master=None, **kwargs):
        QMainWindow.__init__(self, master, **kwargs)
        self.setWindowTitle("Controller mode")
        widget = QWidget(self)
        self.setCentralWidget(widget)
        self.layout = QVBoxLayout(widget)
        self.layouts = []

        # Create widget
        pix_label = QLabel()
        path = os.path.join("images", "ps4_controller.png")
        pixmap = QPixmap(path)
        pixmap = pixmap.scaledToHeight(800)
        pix_label.setPixmap(pixmap)
        self.createLayout([pix_label])

        for l in self.layouts:
            self.layout.addLayout(l)
        self.resize(pixmap.width(),pixmap.height())

    def createLayout(self, widgets):
        new_layout = QHBoxLayout()
        for w in widgets:
            new_layout.addWidget(w)
        self.layouts.append(new_layout)
