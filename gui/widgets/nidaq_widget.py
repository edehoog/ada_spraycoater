from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from pyqtgraph import GraphicsLayoutWidget, mkPen
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
import time

# Generally accepted "visually distinct" colour set
kelly_colours = ['F2F3F4', '222222', 'F3C300', '875692', 'F38400', \
                'A1CAF1', 'BE0032', 'C2B280', '848482', '008856', \
                'E68FAC', '0067A5', 'F99379', '604E97', 'F6A600', \
                'B3446C', 'DCD300', '882D17', '8DB600', '654522', \
                'E25822', '2B3D26']
symbols = ['o', 't', 't1', 't2', 't3', 's', 'p', 'h', 'star', '+', 'd']
# symbols = {1:'o',2:'t',3:'s',4:'p',5:'h',6:'d'}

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
        # colours = ["b", "r"]
        # symbols = ["o", "x"]
        for i in range(len(kelly_colours)):
        # for i in range(2):
            # self.p.append(p.plot([0], [0], pen=mkPen(kelly_colours[i], width=5, symbol=symbols[i])))
            self.p.append(p.plot([time.time()], [0], pen=mkPen(kelly_colours[i], width=5)))

    def plot(self, data):
        time = data["time"]
        vals = data["measurement"]
        # print(vals)
        for i, val in enumerate(vals):
            self.p[i].setData(time, val)
