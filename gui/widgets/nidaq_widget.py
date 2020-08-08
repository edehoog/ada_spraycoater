from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from pyqtgraph import GraphicsLayoutWidget, mkPen
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore

class NIDAQWidget(QWidget):
    """
    Widget containing a QPlot, and probably a QComboBox to shuffle between.
    """

    def __init__(self, master, **kwargs):
        QWidget.__init__(self, master, **kwargs)
        print("NIDAQWidget created")
        min_h = 500
        min_w = 500
        self.setMinimumHeight(min_h)
        self.setMinimumWidth(min_w)
        self.graph_widget = GraphicsLayoutWidget(master)
        self.graph_widget.setMinimumHeight(min_h)
        self.graph_widget.setMinimumWidth(min_w)
        self.graph_widget.setBackground("w")

    def plot(self, data):
        time = data["time"]
        vals = data["measurement"]
        self.graph_widget.clear()
        p = self.graph_widget.addPlot()
        colours = ["b", "r"]
        symbols = ["o", "x"]
        for i, val in enumerate(vals):
            p.plot(time, val, pen=mkPen(colours[i], width=5, symbol=symbols[i]))
