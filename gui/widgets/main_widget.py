from PyQt5.QtWidgets import QMainWindow, QApplication, QPushButton, QWidget, QAction, QTabWidget, QVBoxLayout

class MainWidget(QWidget):
    def __init__(self, parent):
        QWidget.__init__(self, parent)
        self.layout = QVBoxLayout(self)

        # Initialize tab screen
        self.tab_widget = QTabWidget()

        # Add tabs to widget
        self.layout.addWidget(self.tab_widget)

    def add_tab(self, name):
        new_widget = QWidget(self)
        self.tab_widget.addTab(new_widget, name)
        return new_widget
