from PyQt5.QtWidgets import QMainWindow, QApplication, QPushButton, QWidget, QAction, QTabWidget, QVBoxLayout

class MainWidget(QWidget):
    def __init__(self, parent):
        QWidget.__init__(self, parent)
        # super(QWidget, self).__init__(parent)
        self.layout = QVBoxLayout(self)

        # Initialize tab screen
        self.tab_widget = QTabWidget()
        # self.tabs = {}
        # self.tab_widget = QTabWidget()

        # self.tab1 = QWidget()
        # self.tab2 = QWidget()
        # self.tab_widget.resize(300,200)

        # Add tabs
        # self.add_tab("Motors")
        # self.add_tab("Speed")
        # self.add_tab("Hot Plate")
        # self.tab_widget.addTab(self.tab1,"Motors")
        # self.tab_widget.addTab(self.tab2,"Speed")

        # Create first tab
        # self.tab1.layout = QVBoxLayout(self.tab1)
        # self.pushButton1 = QPushButton("PyQt5 button")
        # self.tab1.layout.addWidget(self.pushButton1)
        # self.tab1.setLayout(self.tab1.layout)

        # Add tabs to widget
        self.layout.addWidget(self.tab_widget)
        # self.setLayout(self.layout)

    def add_tab(self, name):
        new_widget = QWidget(self)
        self.tab_widget.addTab(new_widget, name)
        return new_widget
