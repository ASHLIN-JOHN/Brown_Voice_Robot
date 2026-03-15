import sys

from PyQt5 import QtGui
from PyQt5.QtWidgets import QApplication, QDialog
from loginWindowMain import loginWindow
from mainGUIFile import Ui_Dialog

class mainFile(QDialog):
    def __init__(self):
        super(mainFile, self).__init__()
        print("Setting up GUI")
        self.firstui = Ui_Dialog()
        self.firstui.setupUi(self)

        self.firstui.exitbutton.clicked.connect(self.close)
        self.firstui.loginbutton.clicked.connect(self.openLogin)

    def openLogin(self):
        self.login = loginWindow()  # create login window
        self.login.show()
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ui = mainFile()
    ui.show()
    sys.exit(app.exec_())