import sys
from core import *
from PyQt6.QtWidgets import QApplication, QMainWindow, QFileDialog
from PyQt6 import QtSql
from PyQt6.QtGui import QPixmap, QImage
from ui_file import Ui_Form
from io import BytesIO
import shutil
import os
import random


class MyWidget(QMainWindow, Ui_Form):
    def __init__(self):
        self.gm = GameManager()
        super().__init__()
        self.setupUi(self)
        self.init_ui()

    def init_ui(self):
        self.update_board()
        self.pushButton.clicked.connect(self.move_enter)

    def move_enter(self):
        command = self.lineEdit.text()
        self.lineEdit.setText("")
        if command != "":
            if command[0] == ":":
                split_command = command.split()
                if len(split_command) == 2:
                    self.gm.quantum_move(split_command[1])
                elif len(split_command) == 3:
                    self.gm.quantum_move(split_command[1], True, split_command[2])
            else:
                self.gm.normal_move(command)
            self.update_board()

    def update_board(self):
        pixmap = self.pil_to_pixmap(draw_board(self.gm.get_visual_board()))
        self.ChessBoardImage.setPixmap(pixmap)
        self.ChessBoardImage.setScaledContents(True)
        self.label_2.setText(("red turn" if self.gm.boards[0].turn else "blue turn"))
        if self.gm.mate != 0:
            if self.gm.mate == 1:
                self.label.setText("blue wins")
            if self.gm.mate == -1:
                self.label.setText("red wins")

    @staticmethod
    def pil_to_pixmap(pil_image):
        buffer = BytesIO()
        pil_image.save(buffer, format="PNG")

        # Загружаем QImage из байтового буфера
        q_image = QImage()
        q_image.loadFromData(buffer.getvalue(), "PNG")

        # Преобразуем QImage в QPixmap для отображения
        return QPixmap.fromImage(q_image)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = MyWidget()
    ex.show()
    sys.exit(app.exec())
