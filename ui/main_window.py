from PyQt5.QtWidgets import QWidget

from ui.camera_widget import CameraWidget


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        # Window
        self.setWindowTitle("GestureX")

        self.setGeometry(100, 50, 1400, 900)

        self.setStyleSheet("""
            background-color: #111111;
        """)

        # Camera Widget
        self.camera = CameraWidget(self)

        self.camera.move(950, 40)