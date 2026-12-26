
import cv2
import numpy as np

class DrawingCanvas:
    def __init__(self, width=640, height=480):
        # Transparency layer
        self.canvas = np.zeros((height, width, 3), np.uint8)
        self.prev_x, self.prev_y = 0, 0
        self.drawing_color = (0, 255, 255) # Yellow
        self.thickness = 5

    def draw(self, x, y, active=True):
        if not active:
            self.prev_x, self.prev_y = 0, 0
            return self.canvas

        if self.prev_x == 0 and self.prev_y == 0:
            self.prev_x, self.prev_y = x, y

        cv2.line(self.canvas, (self.prev_x, self.prev_y), (x, y), self.drawing_color, self.thickness)
        self.prev_x, self.prev_y = x, y
        return self.canvas

    def clear(self):
        self.canvas = np.zeros_like(self.canvas)

    def get_canvas(self):
        return self.canvas

    def recognize_shape(self):
        # Basic Shape Recognition
        gray = cv2.cvtColor(self.canvas, cv2.COLOR_BGR2GRAY)
        contours, _ = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        shapes = []
        for cnt in contours:
            approx = cv2.approxPolyDP(cnt, 0.04 * cv2.arcLength(cnt, True), True)
            area = cv2.contourArea(cnt)
            
            if area < 1000: continue # Noise filter

            if len(approx) == 3:
                shapes.append("Triangle")
            elif len(approx) == 4:
                # Check aspect ratio for square vs rect
                x, y, w, h = cv2.boundingRect(approx)
                ar = w / float(h)
                if 0.95 <= ar <= 1.05:
                    shapes.append("Square")
                else:
                    shapes.append("Rectangle")
            elif len(approx) > 4:
                shapes.append("Circle") # Roughly
        
        if shapes:
            return ", ".join(shapes)
        return None
