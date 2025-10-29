import cv2
import numpy as np
import time

class DrishtiCamera:
    def __init__(self):
        self.cap = None
        self.is_camera_active = False
        self.camera_index = 0
        
    def start_camera(self, camera_index=0):
        self.camera_index = camera_index
        
        try:
            self.cap = cv2.VideoCapture(camera_index)
            
            if not self.cap.isOpened():
                return False
            
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
            self.cap.set(cv2.CAP_PROP_FPS, 15)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            print(f"[CAMERA] Camera started (320x240 @ 15fps)")
            self.is_camera_active = True
            return True
            
        except Exception as e:
            print(f"Camera error: {e}")
            return False
    
    def get_frame(self):
        if self.cap and self.is_camera_active:
            try:
                ret, frame = self.cap.read()
                if ret and frame is not None:
                    frame = cv2.flip(frame, 1)
                    return True, frame
            except Exception as e:
                print(f"Frame error: {e}")
        return False, None
    
    def draw_detections(self, frame, objects, text, voice_enabled=True, detection_paused=False, fps=0):
        if frame is None:
            return frame
            
        voice_status = "VOICE ON" if voice_enabled else "VOICE OFF"
        cv2.putText(frame, f"DRISHTI - {voice_status}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        cv2.putText(frame, "Q:Quit  V:Voice  S:Speak", (10, frame.shape[0] - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        y_offset = 50
        
        if objects:
            for obj in objects:
                cv2.putText(frame, f"• {obj}", (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 0), 1)
                y_offset += 20
        
        if text:
            cv2.putText(frame, f"Text: {text[:30]}", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
        
        return frame
    
    def stop_camera(self):
        if self.cap:
            self.cap.release()
        self.is_camera_active = False
        cv2.destroyAllWindows()
        print("[STOP] Camera stopped")