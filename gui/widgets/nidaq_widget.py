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
        self.graph_widget.clear()
        p = self.graph_widget.addPlot()
        self.p = []
        colours = ["b", "r"]
        symbols = ["o", "x"]
        for i in range(len(colours)):
            self.p.append(p.plot([0], [0], pen=mkPen(colours[i], width=5, symbol=symbols[i])))
            # self.p.plot(time, 0, pen=mkPen(colours[i], width=5, symbol=symbols[i]))

    def plot(self, data):
        time = data["time"]
        vals = data["measurement"]
        # self.p.clear()
        # colours = ["b", "r"]
        # symbols = ["o", "x"]
        print(time, vals)
        for i, plot in enumerate(self.p):
            # self.p.plot(time, val, pen=mkPen(colours[i], width=5, symbol=symbols[i]))
            print(i, vals)
            plot.setData(time, vals[i])
