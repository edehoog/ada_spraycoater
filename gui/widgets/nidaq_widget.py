from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from pyqtgraph import GraphicsLayoutWidget, mkPen
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
import time

from gui.tools.dicts_lists import kelly_colours

class NIDAQWidget(QWidget):
    """
    Widget containing a QPlot, and probably a QComboBox to shuffle between.
    Plotting is done by setting up the plots once, and then updating the data in place.
    This reduces the number of times needed to recreate the plot item, and fewer resources on background processes.
    This method doesn't cause any issues on Windows PyCharm, but will complain about QTimer errors on Ubuntu.
    Error appears on Ubuntu when switching between plot types.
    """
    def __init__(self, master, task_keys, data_len, **kwargs):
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
        self.plot_combo_box.addItems(task_keys)
        self.plot_button = QPushButton(self, text="Set plot")

        plot_select_layout = QHBoxLayout()
        plot_select_layout.addWidget(self.plot_combo_box)
        plot_select_layout.addWidget(self.plot_button)

        v_layout = QVBoxLayout(self)
        v_layout.addWidget(self.graph_widget)
        v_layout.addLayout(plot_select_layout)

        module = self.plot_combo_box.currentText()
        self.current_plot = module
        self.p = []
        self.set_num_plots(data_len)

    def plot(self, data):
        """
        Get the correct data and send update the plots in-place.
        """
        module = self.current_plot
        time = data[module]["time"]
        vals = data[module]["measurement"]
        if len(vals) == len(self.p):
            for i, val in enumerate(vals):
                self.p[i].setData(time, val)

    def set_plot_target(self, module, n):
        """
        Switch between different measurement types.
        """
        # module, n = args
        self.current_plot = module
        self.set_num_plots(n)

    def set_num_plots(self, n):
        """
        Prepare the plot with the correct number of curves.
        """
        self.graph_widget_plot.clear()
        self.p.clear()
        for i in range(n):
            self.p.append(self.graph_widget_plot.plot([], [], pen=mkPen(kelly_colours[i], width=5)))

    def export_for_save(self):
        """
        Return parameter configurations for save.
        """
        plot_combo_selection = self.plot_combo_box.currentText()

        export_data = { "plot_combo_selection": plot_combo_selection}
        return export_data

    def import_data(self, d):
        """
        Load parameter configurations from a dictionary.
        """
        self.plot_combo_box.setCurrentText(d["plot_combo_selection"])
