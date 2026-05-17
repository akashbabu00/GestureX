class GestureDetector:
    
    # -----------------------------------
    # CHECK FINGERS
    # -----------------------------------
    def fingers_up(self, landmarks):

        fingers = []

        # INDEX
        fingers.append(
            landmarks[8].y < landmarks[6].y
        )

        # MIDDLE
        fingers.append(
            landmarks[12].y < landmarks[10].y
        )

        # RING
        fingers.append(
            landmarks[16].y < landmarks[14].y
        )

        # PINKY
        fingers.append(
            landmarks[20].y < landmarks[18].y
        )

        return fingers

    # -----------------------------------
    # DRAW MODE
    # ONLY INDEX UP
    # -----------------------------------
    def is_draw_mode(self, landmarks):

        fingers = self.fingers_up(landmarks)

        return (
            fingers[0] and
            not fingers[1] and
            not fingers[2] and
            not fingers[3]
        )

    # -----------------------------------
    # IDLE MODE
    # -----------------------------------
    def is_idle_mode(self, landmarks):

        fingers = self.fingers_up(landmarks)

        return not any(fingers)

    # -----------------------------------
    # ERASE MODE
    # OPEN HAND
    # -----------------------------------
    def is_erase_mode(self, landmarks):

        fingers = self.fingers_up(landmarks)

        return (
            fingers[0] and
            fingers[1] and
            fingers[2] and
            fingers[3]
        )

    # -----------------------------------
    # CLICK
    # THUMB + INDEX PINCH
    # -----------------------------------
    def is_click(self, landmarks, w, h):

        thumb = landmarks[4]
        index = landmarks[8]

        tx = int(thumb.x * w)
        ty = int(thumb.y * h)

        ix = int(index.x * w)
        iy = int(index.y * h)

        distance = (
            (tx - ix) ** 2 +
            (ty - iy) ** 2
        ) ** 0.5

        return distance < 40