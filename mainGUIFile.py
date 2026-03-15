# -*- coding: utf-8 -*-

from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_Dialog(object):
    def setupUi(self, Dialog):
        Dialog.setObjectName("Dialog")
        Dialog.resize(1080, 720)
        Dialog.setStyleSheet("background-color: black;")

        # Logo
        self.logo = QtWidgets.QLabel(Dialog)
        self.logo.setGeometry(QtCore.QRect(400, 80, 261, 261))
        self.logo.setPixmap(QtGui.QPixmap("img/logo.png"))
        self.logo.setScaledContents(True)

        # Login Button
        self.loginbutton = QtWidgets.QPushButton(Dialog)
        self.loginbutton.setGeometry(QtCore.QRect(250, 400, 251, 121))
        self.loginbutton.setStyleSheet("""
        QPushButton{
            border-image: url(img/login.png);
            background-color: transparent;
        }
        """)

        # Exit Button
        self.exitbutton = QtWidgets.QPushButton(Dialog)
        self.exitbutton.setGeometry(QtCore.QRect(590, 390, 261, 131))
        self.exitbutton.setStyleSheet("""
        QPushButton{
            border-image: url(img/exit.png);
            background-color: transparent;
        }
        """)

        # Department Label
        self.l1 = QtWidgets.QLabel(Dialog)
        self.l1.setGeometry(QtCore.QRect(250, 610, 591, 61))
        self.l1.setStyleSheet("""
        font: 700 14pt "Bahnschrift";
        color: white;
        background-color: transparent;
        """)
        self.l1.setAlignment(QtCore.Qt.AlignCenter)

        # College Label
        self.label = QtWidgets.QLabel(Dialog)
        self.label.setGeometry(QtCore.QRect(250, 650, 591, 61))
        self.label.setStyleSheet("""
        font: 700 22pt "Bahnschrift";
        color: white;
        background-color: transparent;
        """)
        self.label.setAlignment(QtCore.Qt.AlignCenter)

        self.retranslateUi(Dialog)
        QtCore.QMetaObject.connectSlotsByName(Dialog)

        # Exit button function
        self.exitbutton.clicked.connect(Dialog.close)

    def retranslateUi(self, Dialog):
        _translate = QtCore.QCoreApplication.translate
        Dialog.setWindowTitle(_translate("Dialog", "Brown AI"))

        self.label.setText(_translate(
            "Dialog",
            "St. Joseph's Institute Of Technology"
        ))

        self.l1.setText(_translate(
            "Dialog",
            "Department of Artificial Intelligence and Data Science"
        ))


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    Dialog = QtWidgets.QDialog()
    ui = Ui_Dialog()
    ui.setupUi(Dialog)
    Dialog.show()
    sys.exit(app.exec_())