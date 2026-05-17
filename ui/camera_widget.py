import cv2
import numpy as np

from PyQt5.QtWidgets import QLabel
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import QTimer, Qt

from tracking.hand_tracker import HandTracker
from tracking.gesture_detector import GestureDetector


class CameraWidget(QLabel):

    def __init__(self):
        super().__init__()

        # -----------------------------------
        # WINDOW
        # -----------------------------------
        self.setWindowTitle(
            "GestureX AI Gesture System"
        )

        self.setFixedSize(1400, 900)

        # -----------------------------------
        # CAMERA
        # -----------------------------------
        self.cap = cv2.VideoCapture(0)

        # -----------------------------------
        # TRACKER
        # -----------------------------------
        self.tracker = HandTracker()

        # -----------------------------------
        # GESTURE
        # -----------------------------------
        self.gesture = GestureDetector()

        # -----------------------------------
        # DRAWING CANVAS
        # -----------------------------------
        self.canvas = np.zeros(
            (700, 1000, 3),
            dtype=np.uint8
        )

        # -----------------------------------
        # DRAWING POINTS
        # -----------------------------------
        self.prev_x = None
        self.prev_y = None

        # -----------------------------------
        # SMOOTHING
        # -----------------------------------
        self.smooth_x = None
        self.smooth_y = None

        # -----------------------------------
        # CURRENT COLOR
        # -----------------------------------
        self.current_color = (0,255,255)

        # -----------------------------------
        # TIMER
        # -----------------------------------
        self.timer = QTimer()

        self.timer.timeout.connect(
            self.update_frame
        )

        self.timer.start(10)

    # -----------------------------------
    # SMOOTH POINT
    # -----------------------------------
    def smooth_point(self, x, y):

        alpha = 0.7

        if self.smooth_x is None:

            self.smooth_x = x
            self.smooth_y = y

        self.smooth_x = int(
            alpha * self.smooth_x +
            (1 - alpha) * x
        )

        self.smooth_y = int(
            alpha * self.smooth_y +
            (1 - alpha) * y
        )

        return self.smooth_x, self.smooth_y

    # -----------------------------------
    # UPDATE FRAME
    # -----------------------------------
    def update_frame(self):

        success, frame = self.cap.read()

        if not success:
            return

        # -----------------------------------
        # CAMERA SETTINGS
        # -----------------------------------
        frame = cv2.flip(frame, 1)

        frame = cv2.resize(
            frame,
            (1000, 700)
        )

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = self.tracker.process(rgb)

        # -----------------------------------
        # MAIN UI
        # -----------------------------------
        ui = np.zeros(
            (900, 1400, 3),
            dtype=np.uint8
        )

        # Gradient
        for i in range(900):

            color = (
                int(10 + i * 0.02),
                int(20 + i * 0.04),
                int(40 + i * 0.07)
            )

            cv2.line(
                ui,
                (0, i),
                (1400, i),
                color,
                1
            )

        # -----------------------------------
        # COLOR BUTTONS
        # -----------------------------------
        colors = [
            ((255,0,0), 50),
            ((0,255,0), 170),
            ((0,0,255), 290),
            ((0,255,255), 410)
        ]

        for color, x in colors:

            cv2.rectangle(
                ui,
                (x, 20),
                (x + 80, 80),
                color,
                -1
            )

        # -----------------------------------
        # CAMERA POSITION
        # -----------------------------------
        cam_x = 200
        cam_y = 100

        # -----------------------------------
        # PROCESS HANDS
        # -----------------------------------
        if results.multi_hand_landmarks:

            for hand_index, handLms in enumerate(
                results.multi_hand_landmarks
            ):

                # Hand Label
                hand_label = results.multi_handedness[
                    hand_index
                ].classification[0].label

                # Draw Landmarks
                self.tracker.mpDraw.draw_landmarks(
                    frame,
                    handLms,
                    self.tracker.mpHands.HAND_CONNECTIONS
                )

                landmarks = handLms.landmark

                h, w, c = frame.shape

                # Index Finger
                ix = int(landmarks[8].x * w)
                iy = int(landmarks[8].y * h)

                # Wrist
                wx = int(landmarks[0].x * w)
                wy = int(landmarks[0].y * h)

                # -----------------------------------
                # CLICK COLOR SELECT
                # -----------------------------------
                if self.gesture.is_click(
                    landmarks,
                    w,
                    h
                ):

                    if iy < 100:

                        if 50 < ix < 130:
                            self.current_color = (255,0,0)

                        elif 170 < ix < 250:
                            self.current_color = (0,255,0)

                        elif 290 < ix < 370:
                            self.current_color = (0,0,255)

                        elif 410 < ix < 490:
                            self.current_color = (0,255,255)

                # -----------------------------------
                # RIGHT HAND
                # -----------------------------------
                if hand_label == "Right":

                    gesture = "IDLE"

                    # DRAW
                    if self.gesture.is_draw_mode(
                        landmarks
                    ):

                        gesture = "DRAW"

                        sx, sy = self.smooth_point(
                            ix,
                            iy
                        )

                        if self.prev_x is None:

                            self.prev_x = sx
                            self.prev_y = sy

                        cv2.line(
                            self.canvas,
                            (self.prev_x, self.prev_y),
                            (sx, sy),
                            self.current_color,
                            6
                        )

                        self.prev_x = sx
                        self.prev_y = sy

                        cv2.circle(
                            frame,
                            (sx, sy),
                            15,
                            (255,0,255),
                            -1
                        )

                    # CLICK
                    elif self.gesture.is_click(
                        landmarks,
                        w,
                        h
                    ):

                        gesture = "CLICK"

                    # IDLE
                    elif self.gesture.is_idle_mode(
                        landmarks
                    ):

                        gesture = "IDLE"

                        self.prev_x = None
                        self.prev_y = None

                    # SHOW TEXT
                    cv2.putText(
                        frame,
                        f"RIGHT : {gesture}",
                        (wx - 20, wy - 20),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0,255,255),
                        3
                    )

                # -----------------------------------
                # LEFT HAND
                # -----------------------------------
                elif hand_label == "Left":

                    gesture = "IDLE"

                    # ERASE
                    if self.gesture.is_erase_mode(
                        landmarks
                    ):

                        gesture = "ERASE"

                        # Palm center
                        px = int(
                            landmarks[9].x * w
                        )

                        py = int(
                            landmarks[9].y * h
                        )

                        # Erase
                        cv2.circle(
                            self.canvas,
                            (px, py),
                            80,
                            (0,0,0),
                            -1
                        )

                        # Visual
                        cv2.circle(
                            frame,
                            (px, py),
                            80,
                            (0,0,255),
                            4
                        )

                    # SELECT
                    elif self.gesture.is_click(
                        landmarks,
                        w,
                        h
                    ):

                        gesture = "SELECT"

                    # SHOW TEXT
                    cv2.putText(
                        frame,
                        f"LEFT : {gesture}",
                        (wx - 20, wy - 20),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (255,255,0),
                        3
                    )

        else:

            self.prev_x = None
            self.prev_y = None

        # -----------------------------------
        # MERGE DRAWINGS
        # -----------------------------------
        frame = cv2.add(
            frame,
            self.canvas
        )

        # -----------------------------------
        # PLACE CAMERA
        # -----------------------------------
        ui[
            cam_y:cam_y + 700,
            cam_x:cam_x + 1000
        ] = frame

        # Border
        cv2.rectangle(
            ui,
            (cam_x, cam_y),
            (cam_x + 1000, cam_y + 700),
            (255,255,255),
            2
        )

        # -----------------------------------
        # TITLE
        # -----------------------------------
        cv2.putText(
            ui,
            "GestureX AI Gesture System",
            (430, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255,255,255),
            3
        )

        # -----------------------------------
        # GUIDE
        # -----------------------------------
        cv2.putText(
            ui,
            "RIGHT HAND : DRAW / CLICK",
            (40, 840),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,255),
            2
        )

        cv2.putText(
            ui,
            "LEFT HAND : ERASE / SELECT",
            (40, 880),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255,255,0),
            2
        )

        # -----------------------------------
        # CONVERT TO QT
        # -----------------------------------
        rgb_ui = cv2.cvtColor(
            ui,
            cv2.COLOR_BGR2RGB
        )

        h, w, ch = rgb_ui.shape

        bytes_per_line = ch * w

        qt_image = QImage(
            rgb_ui.data,
            w,
            h,
            bytes_per_line,
            QImage.Format_RGB888
        )

        pixmap = QPixmap.fromImage(
            qt_image
        )

        self.setPixmap(
            pixmap.scaled(
                self.width(),
                self.height(),
                Qt.KeepAspectRatio
            )
        )

    # -----------------------------------
    # CLOSE EVENT
    # -----------------------------------
    def closeEvent(self, event):

        self.cap.release()

        event.accept()