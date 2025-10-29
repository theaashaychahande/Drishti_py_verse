# Drishti - AI Vision Assistant

Drishti (Sanskrit for 'sight' or 'vision') is an AI-powered vision assistant that helps describe the world around you. It can detect objects, read text, and provide audio descriptions through both a desktop application and a web interface.

## Features

- Object detection using computer vision
- Text recognition (OCR)
- Real-time audio narration
- Web and desktop interfaces
- Live camera streaming
- Image upload analysis
- Image filtering options (grayscale, sepia, invert, blur)

## Prerequisites

- Python 3.7 or higher
- A camera (webcam) for live detection
- Internet connection for initial setup (downloads YOLO model files)
- Windows operating system (for text-to-speech functionality)

## Installation

1. Clone or download this repository
2. Install the required packages:
   ```
   pip install -r requirements.txt
   ```
3. On first run, the application will automatically download YOLO model files if they're not present

## Running the Application

### Desktop Application
Run the main desktop application with:
```
python main.py
```

### Web Application
Run the web interface with:
```
python app.py
```

Then open your browser and go to `http://localhost:5000`

### Alternative Web Application (Streamlit)
Run the alternative Streamlit web interface with:
```
streamlit run web_app.py
```

## Web Interface Usage

1. **Upload Mode**: 
   - Click "Upload Image" to analyze a static image
   - Drag and drop an image or click to select one
   - Click "Analyze Image" to process it

2. **Live Camera Mode**:
   - Click "Live Camera" to switch to camera mode
   - Click "Start Camera" to begin streaming
   - The system will automatically analyze frames every 3 seconds
   - Click "Stop Camera" when finished

## How It Works

- When objects are detected, the system will audibly announce "Object detected" followed by the object names
- Text found in images will be read aloud
- Visual bounding boxes are drawn around detected objects

## Supported Objects

The system can detect common objects including:
- People
- Vehicles (cars, bicycles, motorcycles, buses, trucks)
- Animals (cats, dogs, birds)
- Furniture (chairs, sofas)
- Objects (potted plants, bottles, cups, books, cell phones, laptops)

## Troubleshooting

- If you don't hear audio:
  - Ensure your system audio is working
  - The application uses Windows PowerShell TTS engine
  - Check console logs for any TTS error messages

- If the camera doesn't start:
  - Check that no other application is using the camera
  - Ensure your camera permissions are enabled

- If object detection isn't working:
  - Ensure YOLO files are downloaded (happens automatically on first run)
  - Check console logs for any error messages

- If you see errors related to YOLO model files:
  - Delete existing model files and run the application again to re-download them
