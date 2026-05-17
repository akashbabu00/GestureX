import cv2


class Eraser:

    def erase(self, canvas, x, y):

        cv2.circle(
            canvas,
            (x, y),
            40,
            (0, 0, 0),
            -1
        )