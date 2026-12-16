from PyQt5 import QtCore, QtGui, QtWidgets


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(550, 350)
        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.gridLayout = QtWidgets.QGridLayout(self.centralwidget)
        self.gridLayout.setObjectName("gridLayout")
        self.title = QtWidgets.QLabel(self.centralwidget)
        font = QtGui.QFont()
        font.setPointSize(16)
        font.setBold(True)
        self.title.setFont(font)
        self.title.setAlignment(QtCore.Qt.AlignCenter)
        self.title.setObjectName("title")
        self.gridLayout.addWidget(self.title, 0, 0, 1, 2)
        self.btn_generate_keys = QtWidgets.QPushButton(self.centralwidget)
        self.btn_generate_keys.setObjectName("btn_generate_keys")
        self.gridLayout.addWidget(self.btn_generate_keys, 0, 2, 1, 1)
        self.lbl_info = QtWidgets.QLabel(self.centralwidget)
        self.lbl_info.setObjectName("lbl_info")
        self.gridLayout.addWidget(self.lbl_info, 1, 0, 1, 1)
        self.txt_info = QtWidgets.QPlainTextEdit(self.centralwidget)
        self.txt_info.setObjectName("txt_info")
        self.gridLayout.addWidget(self.txt_info, 1, 1, 1, 2)
        self.lbl_signature = QtWidgets.QLabel(self.centralwidget)
        self.lbl_signature.setObjectName("lbl_signature")
        self.gridLayout.addWidget(self.lbl_signature, 2, 0, 1, 1)
        self.txt_signature = QtWidgets.QPlainTextEdit(self.centralwidget)
        self.txt_signature.setObjectName("txt_signature")
        self.gridLayout.addWidget(self.txt_signature, 2, 1, 1, 2)
        self.btn_sign = QtWidgets.QPushButton(self.centralwidget)
        self.btn_sign.setObjectName("btn_sign")
        self.gridLayout.addWidget(self.btn_sign, 4, 1, 1, 1)
        self.btn_verify = QtWidgets.QPushButton(self.centralwidget)
        self.btn_verify.setObjectName("btn_verify")
        self.gridLayout.addWidget(self.btn_verify, 4, 2, 1, 1)
        MainWindow.setCentralWidget(self.centralwidget)
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        self.statusbar.setObjectName("statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "ECC | Bài thực hành 3"))
        self.title.setText(_translate("MainWindow", "ECC CIPHER"))
        self.btn_generate_keys.setText(_translate("MainWindow", "Tạo cặp khóa"))
        self.lbl_info.setText(_translate("MainWindow", "Thông điệp"))
        self.lbl_signature.setText(_translate("MainWindow", "Chữ ký"))
        self.btn_sign.setText(_translate("MainWindow", "Ký"))
        self.btn_verify.setText(_translate("MainWindow", "Xác minh"))


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    MainWindow = QtWidgets.QMainWindow()
    ui = Ui_MainWindow()
    ui.setupUi(MainWindow)
    MainWindow.show()
    sys.exit(app.exec_())
