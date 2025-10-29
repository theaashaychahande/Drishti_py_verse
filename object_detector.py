import cv2
import numpy as np
import os

class DrishtiObjectDetector:
    def __init__(self):
        print("[ROCKET] Loading AI Object Detection...")
        self.setup_yolo()
        self.last_boxes = []  # list of dicts: {x, y, side, label, conf, color}
        
    def setup_yolo(self):
        try:
            self.load_yolo_or_raise()
            print(f"[CHECK] YOLO loaded - Can detect {len(self.target_classes)} object types")
        except Exception as e:
            print(f"[CROSS] YOLO setup failed: {e}")
            print("[LIGHT_BULB] Downloading required files...")
            self.download_yolo_files()
            self.load_yolo_or_raise()

    def load_yolo_or_raise(self):
        """Try loading standard or tiny YOLO models. Raise on failure."""
        candidates = [
            ("yolov3.cfg", "yolov3.weights"),
            ("yolov3-tiny.cfg", "yolov3-tiny.weights"),
        ]
        last_error = None
        for cfg, weights in candidates:
            if os.path.exists(cfg) and os.path.exists(weights):
                try:
                    self.net = cv2.dnn.readNetFromDarknet(cfg, weights)
                    self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
                    self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
                    layer_names = self.net.getLayerNames()
                    u = self.net.getUnconnectedOutLayers()
                    indices = []
                    for i in u:
                        if isinstance(i, (int, np.integer)):
                            indices.append(int(i) - 1)
                        else:
                            indices.append(int(i[0]) - 1)
                    self.output_layers = [layer_names[i] for i in indices]
                    with open('coco.names', 'r') as f:
                        self.classes = [line.strip() for line in f.readlines()]
                    self.target_classes = ['person', 'car', 'bicycle', 'motorcycle', 'bus', 'truck', 
                                           'cat', 'dog', 'bird', 'chair', 'sofa', 'pottedplant', 
                                           'bottle', 'cup', 'book', 'cell phone', 'laptop']
                    return
                except Exception as e:
                    last_error = e
                    continue
        if last_error:
            raise last_error
        raise RuntimeError("YOLO model files not found")
    
    def download_yolo_files(self):
        """Download YOLO files if missing"""
        import urllib.request
        import os
        
        files = {
            'yolov3.cfg': 'https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3.cfg',
            'yolov3-tiny.cfg': 'https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3-tiny.cfg',
            'coco.names': 'https://raw.githubusercontent.com/pjreddie/darknet/master/data/coco.names',
            'yolov3-tiny.weights': 'https://pjreddie.com/media/files/yolov3-tiny.weights'
        }
        
        for filename, url in files.items():
            if not os.path.exists(filename):
                print(f"[DOWNLOAD] Downloading {filename}...")
                try:
                    urllib.request.urlretrieve(url, filename)
                    print(f"[CHECK] Downloaded {filename}")
                except Exception as e:
                    print(f"[CROSS] Failed to download {filename}: {e}")
        
        if not os.path.exists('yolov3.weights') and not os.path.exists('yolov3-tiny.weights'):
            print("[CROSS] No YOLO weights found.")
            print("💡 Recommended: auto-downloaded yolov3-tiny.weights should be present. If not, check network.")
            print("💡 Alternatively, download full weights: https://pjreddie.com/media/files/yolov3.weights and save as 'yolov3.weights'")
    
    def detect_objects(self, frame):
        if frame is None:
            return []
        
        try:
            blob = cv2.dnn.blobFromImage(frame, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
            self.net.setInput(blob)
            outputs = self.net.forward(self.output_layers)
            
            objects = self.process_detections(outputs, frame)
            return objects
            
        except Exception as e:
            print(f"❌ Detection error: {e}")
            return []
    
    def process_detections(self, outputs, frame):
        height, width = frame.shape[:2]
        boxes = []
        confidences = []
        class_ids = []
        objects = []
        drawn_boxes = []
        
        for output in outputs:
            for detection in output:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                
                if confidence > 0.5 and self.classes[class_id] in self.target_classes:
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)
                    
                    x = int(center_x - w / 2)
                    y = int(center_y - h / 2)
                    
                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    class_ids.append(class_id)
        
        indices = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
        
        if len(indices) > 0:
            for i in indices.flatten():
                label = self.classes[class_ids[i]]
                confidence = confidences[i]
                objects.append(f"{label} ({confidence:.1f})")
                x, y, w, h = boxes[i]
                side = max(w, h)
                cx = x + w // 2
                cy = y + h // 2
                sx = max(0, cx - side // 2)
                sy = max(0, cy - side // 2)
                sx = min(sx, frame.shape[1] - side)
                sy = min(sy, frame.shape[0] - side)
                color = (0, 255, 0)
                cv2.rectangle(frame, (int(sx), int(sy)), (int(sx + side), int(sy + side)), color, 3)
                cv2.putText(frame, f"{label} {confidence:.2f}", (int(sx), int(sy) - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                drawn_boxes.append({
                    'x': int(sx), 'y': int(sy), 'side': int(side),
                    'label': label, 'conf': float(confidence), 'color': color
                })
        if drawn_boxes:
            self.last_boxes = drawn_boxes
        
        return objects

    def annotate_frame(self, frame):
        if frame is None or not self.last_boxes:
            return frame
        for b in self.last_boxes:
            x, y, side = b['x'], b['y'], b['side']
            color = b.get('color', (0, 255, 0))
            label = b.get('label', '')
            conf = b.get('conf', None)
            cv2.rectangle(frame, (x, y), (x + side, y + side), color, 2)
            if label:
                text = f"{label} {conf:.2f}" if conf is not None else label
                cv2.putText(frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        return frame

class SimpleObjectDetector:
    def __init__(self):
        print("[WRENCH] Using simple object detection")
        self.last_boxes = []
        
    def detect_objects(self, frame):
        objects = []
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)
        
        if not hasattr(self, 'previous_frame'):
            self.previous_frame = gray
            return []
        

        frame_diff = cv2.absdiff(self.previous_frame, gray)
        self.previous_frame = gray
        
        _, thresh = cv2.threshold(frame_diff, 25, 255, cv2.THRESH_BINARY)
        moving_pixels = cv2.countNonZero(thresh)
        drawn_boxes = []
        if moving_pixels > 500:
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if contours:
                c = max(contours, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(c)
                side = max(w, h)
                cx = x + w // 2
                cy = y + h // 2
                sx = max(0, cx - side // 2)
                sy = max(0, cy - side // 2)
                sx = min(sx, frame.shape[1] - side)
                sy = min(sy, frame.shape[0] - side)
                color = (0, 255, 255)
                cv2.rectangle(frame, (int(sx), int(sy)), (int(sx + side), int(sy + side)), color, 3)
                drawn_boxes.append({'x': int(sx), 'y': int(sy), 'side': int(side), 'label': 'moving object', 'conf': None, 'color': color})
                objects.append("moving object")
        if drawn_boxes:
            self.last_boxes = drawn_boxes
        
        return objects

    def annotate_frame(self, frame):
        if frame is None or not self.last_boxes:
            return frame
        for b in self.last_boxes:
            x, y, side = b['x'], b['y'], b['side']
            color = b.get('color', (0, 255, 255))
            label = b.get('label', '')
            cv2.rectangle(frame, (x, y), (x + side, y + side), color, 2)
            if label:
                cv2.putText(frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        return frame