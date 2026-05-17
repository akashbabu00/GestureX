import numpy as np
import cv2


class DrawingCanvas:

    def __init__(self, width=1400, height=900):

        self.canvas = np.zeros(
            (height, width, 3),
            dtype=np.uint8
        )

        self.prev_x = 0
        self.prev_y = 0

    # -----------------------------------
    # DRAW LINE
    # -----------------------------------
    def draw(self, x, y, color, thickness):

        if self.prev_x == 0 and self.prev_y == 0:

            self.prev_x = x
            self.prev_y = y

        cv2.line(
            self.canvas,
            (self.prev_x, self.prev_y),
            (x, y),
            color,
            thickness
        )

        self.prev_x = x
        self.prev_y = y

    # -----------------------------------
    # RESET POINTS
    # -----------------------------------
    def reset(self):

        self.prev_x = 0
        self.prev_y = 0