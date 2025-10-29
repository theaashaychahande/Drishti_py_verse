import cv2
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from camera_vision import DrishtiCamera
from object_detector import DrishtiObjectDetector, SimpleObjectDetector
from text_reader import DrishtiTextReader
from voice_narrator import DrishtiVoiceNarrator

class Drishti:
    def __init__(self):
        print("[ROCKET] Starting Drishti with AI Object Detection...")
        
        self.camera = DrishtiCamera()
        self.text_reader = DrishtiTextReader()
        self.voice_narrator = DrishtiVoiceNarrator()
        
        try:
            self.object_detector = DrishtiObjectDetector()
        except:
            print("[WRENCH] Using simple detection (AI not available)")
            self.object_detector = SimpleObjectDetector()
        
        self.is_running = False
        self.voice_enabled = True
        self.last_detection_time = 0
        self.detection_interval = 3
        
    def start(self):
        print("[SPEAKER] Voice: ON | Q=Quit | V=Voice | S=Speak")
        print("Target Point camera at people, vehicles, objects...")
        
        if self.voice_enabled:
            self.voice_narrator.speak("Drishti AI active. Point me at objects.")
        
        if not self.camera.start_camera():
            print("❌ Failed to start camera")
            return
        
        self.is_running = True
        self.main_loop()
    
    def main_loop(self):
        while self.is_running:
            success, frame = self.camera.get_frame()
            if not success:
                print("[CROSS] Camera frame error")
                break
            
            current_time = time.time()
            
            if current_time - self.last_detection_time > self.detection_interval:
                objects = self.object_detector.detect_objects(frame)
                
                if objects:
                    if self.voice_enabled:
                        print("[SPEAKER] Speaking: Object detected (periodic)")
                        import winsound
                        winsound.Beep(800, 200)
                        self.voice_narrator.speak("Object detected")
                    print(f"[CHECK] Detected: {objects}")
                else:
                    print("[MAGNIFYING_GLASS] No objects detected - try pointing at people or vehicles")
                
                self.last_detection_time = current_time
            
            if hasattr(self.object_detector, 'annotate_frame'):
                frame = self.object_detector.annotate_frame(frame)

            cv2.putText(frame, "Drishti AI - Point at objects", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.putText(frame, "Q=Quit V=Voice S=Speak T=Test", (10, frame.shape[0] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
            
            cv2.imshow('Drishti AI - Object Detection', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('v'):
                self.voice_enabled = not self.voice_enabled
                status = "ON" if self.voice_enabled else "OFF"
                print(f"[SPEAKER] Voice {status}")
            elif key == ord('s'):
                objects = self.object_detector.detect_objects(frame)
                if self.voice_enabled and objects:
                    print("[SPEAKER] Speaking: Object detected")
                    import winsound
                    winsound.Beep(800, 200)
                    self.voice_narrator.speak("Object detected")
            elif key == ord('t'):
                if self.voice_enabled:
                    print("[SPEAKER] Speaking: Object detected (test)")
                    import winsound
                    winsound.Beep(800, 200)
                    self.voice_narrator.speak("Object detected: moving object")
    
    def stop(self):
        self.is_running = False
        self.camera.stop_camera()
        cv2.destroyAllWindows()
        print("[STOP] Drishti stopped")

if __name__ == "__main__":
    print("DRISHTI - AI Object Detection")
    print("=" * 50)
    drishti = Drishti()
    
    try:
        drishti.start()
    except KeyboardInterrupt:
        print("\nStopping...")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        drishti.stop()