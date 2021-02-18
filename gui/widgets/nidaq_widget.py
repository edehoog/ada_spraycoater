from PyQt5.QtWidgets import QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QLineEdit, QCheckBox
from pyqtgraph import GraphicsLayoutWidget, mkPen, ValueLabel
from PyQt5.QtGui import QIntValidator, QDoubleValidator
from PyQt5 import QtCore
import time

from src.spraycoater.tools.dicts_lists import kelly_colours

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
        v_layout = QVBoxLayout(self)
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

        v_layout.addWidget(self.graph_widget)



        temp_label = QLabel(self, text="Temp in deg C: ")
        self.temp_fields = []
        # self.temp_field = QLabel(self, text="")

        self.temp_layout = QHBoxLayout()
        self.temp_layout.addWidget(temp_label)
        # self.temp_layout.addWidget(self.temp_field)
        v_layout.addLayout(self.temp_layout)

        plot_select_layout = QHBoxLayout()
        plot_select_layout.addWidget(self.plot_combo_box)
        plot_select_layout.addWidget(self.plot_button)

        v_layout.addWidget(self.graph_widget)
        v_layout.addLayout(plot_select_layout)

        module = self.plot_combo_box.currentText()
        self.current_plot = module
        self.temp_fields = []
        self.p = []
        # self.value_labels = []
        self.set_num_plots(data_len)

        # for vl in self.value_labels:
        #     vl.setValue(100)
        #     self.graph_widget.addItem(vl)
        #

    def plot(self, data):
        """
        Get the correct data and send update the plots in-place.
        """
        module = self.current_plot
        time = data[module]["time"]
        vals = data[module]["measurement"]
        if len(vals) == len(self.p):
<<<<<<< HEAD
            for i, val in enumerate(vals):
                # if i != 0:
                self.p[i].setData(time, val)
                self.temp_fields[i].setText(str(vals[i][-1]))
=======
            for i, (plot, val) in enumerate(zip(self.p, vals)):
                plot.setData(time, val)
                self.temp_fields[i].setText(f"{vals[i][-1]:.2f}")
                # label.text = "ASDF"
            # for i, val in enumerate(vals):
            #     if i != 0:
            #         pass
            #         self.p[i].setData(time, val)
            #         self.value_labels[]
        # self.text_item.setParentItem(self.p[0])

>>>>>>> 38d6619bff8d5e3e32afc1c2e91d09021dbafc01
        # Write to the temp field
        # self.temp_field.setText(str(vals[2][-1]))

    def set_plot_target(self, module, n):
        """
        Switch between different measurement types.
        """
        self.current_plot = module
        self.set_num_plots(n)

    def set_num_plots(self, n):
        """
        Prepare the plot with the correct number of curves.
        """
        self.graph_widget_plot.clear()
        # self.value_labels.clear()
        self.p.clear()
        self.temp_fields.clear()
        for i in range(n):
            self.p.append(self.graph_widget_plot.plot([], [], pen=mkPen(kelly_colours[i], width=5), name=f"TC{i}"))
            self.temp_fields.append(QLabel(self, text=""))
        for tf in self.temp_fields:
            self.temp_layout.addWidget(tf)
            # self.value_labels.append(self.value_layout.addLabel(text=f"TC{i}:", row=i, col=0, color=kelly_colours[i], size='10pt'))
        # self.graph_widget.addLabel(text="TEST")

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
