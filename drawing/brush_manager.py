class BrushManager:
    
    def __init__(self):

        self.current_color = (0, 255, 255)

        self.brush_thickness = 5

    # -----------------------------------
    # CHANGE COLOR
    # -----------------------------------
    def set_color(self, color):

        self.current_color = color