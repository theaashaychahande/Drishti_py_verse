import cv2
import numpy as np
from flask import Flask, render_template, request, jsonify, Response
import base64
import io
from PIL import Image
import threading
import time
from object_detector import DrishtiObjectDetector
from text_reader import DrishtiTextReader
from voice_narrator import DrishtiVoiceNarrator

app = Flask(__name__)

try:
    object_detector = DrishtiObjectDetector()
except Exception as e:
    print(f"Failed to initialize AI object detector: {e}")
    from object_detector import SimpleObjectDetector
    object_detector = SimpleObjectDetector()

text_reader = DrishtiTextReader()
voice_narrator = DrishtiVoiceNarrator()

import time
time.sleep(0.1)


camera = None
is_streaming = False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_image():
    try:
        image_data = request.json['image']
        image_data = image_data.split(',')[1]
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))
        
        frame = np.array(image)
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        
        objects = object_detector.detect_objects(frame)
        text = text_reader.extract_text(frame)
        print(f"Detected objects: {objects}")
        print(f"Detected text: {text}")
        
        if objects or text:
            narration = ""
            if objects:
                narration += f"Object detected: {', '.join(objects)}. "
            if text:
                narration += f"Text detected: {text}"
            print(f"[APP] Calling voice_narrator.speak with: {narration}")
            voice_narrator.speak(narration)
        
        return jsonify({
            'objects': objects,
            'text': text
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/start_camera')
def start_camera():
    global camera, is_streaming
    try:
        if camera is None:
            camera = cv2.VideoCapture(0)
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            camera.set(cv2.CAP_PROP_FPS, 30)
        
        is_streaming = True
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/stop_camera')
def stop_camera():
    global camera, is_streaming
    is_streaming = False
    if camera is not None:
        camera.release()
        camera = None
    return jsonify({'status': 'success'})


@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

def generate_frames():
    global camera, is_streaming
    last_detection_time = 0
    detection_interval = 3
    
    while is_streaming:
        if camera is None:
            break
            
        success, frame = camera.read()
        if not success:
            break
        else:
            current_time = time.time()
            if current_time - last_detection_time > detection_interval:
                objects = object_detector.detect_objects(frame)
                print(f"Detected objects: {objects}")
                if objects:
                    narration = f"Object detected: {', '.join(objects)}"
                    print(f"[APP] Calling voice_narrator.speak with: {narration}")
                    voice_narrator.speak(narration)
                last_detection_time = current_time
            
            ret, buffer = cv2.imencode('.jpg', frame)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
