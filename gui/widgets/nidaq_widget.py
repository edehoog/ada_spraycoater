from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from pyqtgraph import GraphicsLayoutWidget, mkPen
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
import time

# Generally accepted "visually distinct" colour set
kelly_colours = ['222222', 'F3C300', '875692', 'F38400', \
                'A1CAF1', 'BE0032', 'C2B280', '848482', '008856', \
                'E68FAC', '0067A5', 'F99379', '604E97', 'F6A600', \
                'B3446C', 'DCD300', '882D17', '8DB600', '654522', \
                'E25822', '2B3D26']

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
        self.graph_widget = GraphicsLayoutWidget(self)
        self.graph_widget.setMinimumHeight(min_h)
        self.graph_widget.setMinimumWidth(min_w)
        self.graph_widget.setBackground('F2F3F4')
        self.graph_widget.clear()
        self.graph_widget_plot = self.graph_widget.addPlot()

        self.plot_combo_box = QComboBox(self)
        self.plot_button = QPushButton(self, text="Set plot")

        plot_select_layout = QHBoxLayout()
        plot_select_layout.addWidget(self.plot_combo_box)
        plot_select_layout.addWidget(self.plot_button)

        v_layout = QVBoxLayout(self)
        v_layout.addWidget(self.graph_widget)
        v_layout.addLayout(plot_select_layout)

        self.current_plot = ""
        self.p = []

    def plot(self, data):
        module = self.current_plot
        time = data[module]["time"]
        vals = data[module]["measurement"]
        if len(vals) == len(self.p):
            for i, val in enumerate(vals):
                self.p[i].setData(time, val)
                # print(time, val)

    def set_plot_target(self, module, n):
        # module, n = args
        self.current_plot = module
        self.set_num_plots(n)

    def set_num_plots(self, n):
        self.graph_widget_plot.clear()
        self.p.clear()
        for i in range(n):
            self.p.append(self.graph_widget_plot.plot([], [], pen=mkPen(kelly_colours[i], width=5)))