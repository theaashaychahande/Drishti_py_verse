import cv2
import numpy as np

class DrishtiTextReader:
    def __init__(self):
        pass
    
    def extract_text(self, frame):
        try:
            small = cv2.resize(frame, (160, 120))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            
            edges = cv2.Canny(gray, 50, 150)
            if cv2.countNonZero(edges) > 1000:
                return "Text detected"
            return ""
        except:
            return ""