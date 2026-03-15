import sys

from PyQt5 import QtGui
from PyQt5.QtWidgets import QApplication, QWidget, QLineEdit

from loginWindowGUI import Ui_loginWindowClass
from brownmain import brownmain

class loginWindow(QWidget):
    def __init__(self):
        super(loginWindow , self).__init__()
        print("Setting up GUI")
        self.loginui = Ui_loginWindowClass()
        self.loginui.setupUi(self)
        self.loginui.accessdenied.hide()
        self.loginui.passwordentry.setEchoMode(QLineEdit.Password)
        self.loginui.pushButton_4.clicked.connect(self.validateLogin)

        self.loginui.pushButton_2.clicked.connect(self.retryButton)

        self.loginui.pushButton_3.clicked.connect(self.close)

        self.brown_window = None


        self.loginui.accessdeniedMovie = QtGui.QMovie("E:\\Brown\\loginWindow\\img\\accessdenied.gif")
        self.loginui.accessdenied.setMovie(self.loginui.accessdeniedMovie)


    def retryButton(self):
        self.loginui.usernameentry.clear()
        self.loginui.passwordentry.clear()
        self.loginui.accessdenied.hide()

    def validateLogin(self):
        username = self.loginui.usernameentry.text()
        password = self.loginui.passwordentry.text()
        if username == "ads" and password == "ads":
            print("Login Successful")
            self.stopMovie()
            self.openBrownMain()
        else:
            self.playMovie()

    def openBrownMain(self):
        self.brown_window = brownmain()
        self.brown_window.show()
        self.close()

    def playMovie(self):
        self.loginui.accessdenied.show()
        self.loginui.accessdeniedMovie.start()

    def stopMovie(self):
        self.loginui.accessdenied.hide()
        self.loginui.accessdeniedMovie.stop()



if __name__ == "__main__":
    app = QApplication(sys.argv)
    ui = loginWindow()
    ui.show()
    sys.exit(app.exec_())