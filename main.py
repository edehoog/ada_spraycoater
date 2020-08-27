import sys
from PyQt5.QtWidgets import QMainWindow, QApplication
from gui import GUIController

class App(QMainWindow):

    def __init__(self):
        """
        Start the main window of the PyQt GUI and start instantiating the GUI controller and the various widgets.
        """
        QMainWindow.__init__(self)
        title = "Boreas v0.2"
        self.setWindowTitle(title)
        self.controller = GUIController(self)
        self.show()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.main_application = App()
    app.exec()
