import sys

from PyQt5.QtWidgets import QApplication

from ui.camera_widget import CameraWidget


app = QApplication(sys.argv)

window = CameraWidget()

window.show()

sys.exit(app.exec_())