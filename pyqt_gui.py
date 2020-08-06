import sys
from PyQt5.QtWidgets import QMainWindow, QApplication, QPushButton, QWidget, QAction, QTabWidget, QVBoxLayout
# from PyQt5.QtGui import QIcon
from PyQt5.QtCore import pyqtSlot
from pyqt_gui import GUIController
from pyqt_gui.widgets import MainWidget

class App(QMainWindow):

    def __init__(self):
        QMainWindow.__init__(self)
        title = "Boreas v0.2"
        self.setWindowTitle(title)

        # main_widget = MainWidget(self)
        # self.setCentralWidget(main_widget)
        self.controller = GUIController(self)
        self.show()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.main_application = App()
    app.exec()
