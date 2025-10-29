import streamlit as st
import cv2
import numpy as np
from PIL import Image
import tempfile
import os

from object_detector import DrishtiObjectDetector
from text_reader import DrishtiTextReader

st.set_page_config(
    page_title="Drishti - Web Vision Assistant",
    page_icon="👁️",
    layout="wide"
)

st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #FF4B4B;
        text-align: center;
    }
    .sub-header {
        color: #1F51FF;
        font-size: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.markdown('<h1 class="main-header">👁️ Drishti</h1>', unsafe_allow_html=True)
    st.markdown('<h3 class="sub-header">Your Web-Based Vision Assistant</h3>', unsafe_allow_html=True)
    
    st.write("Upload an image or use your webcam to get a description of what Drishti sees!")
    
    object_detector = DrishtiObjectDetector()
    text_reader = DrishtiTextReader()
    
    st.sidebar.title("Settings")
    analysis_mode = st.sidebar.radio(
        "Choose Input Mode:",
        ["Upload Image", "Webcam Photo"]
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Input Image")
        
        if analysis_mode == "Upload Image":
            uploaded_file = st.file_uploader("Choose an image...", type=['jpg', 'png', 'jpeg'])
            
            if uploaded_file is not None:
                image = Image.open(uploaded_file)
                st.image(image, caption='Uploaded Image', use_column_width=True)
                
                frame = np.array(image)
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                
                with st.spinner("Drishti is analyzing..."):
                    objects = object_detector.detect_objects(frame)
                    text = text_reader.extract_text(frame)
                with col2:
                    st.subheader("Analysis Results")
                    
                    if objects:
                        st.success("🎯 Objects Detected:")
                        for obj in objects:
                            st.write(f"• {obj}")
                    else:
                        st.info("🔍 No prominent objects detected")
                    
                    if text:
                        st.success("📖 Text Found:")
                        st.write(text)
                    else:
                        st.info("📝 No text detected")
        
        else:  # Webcam mode
            st.info("📷 Click below to take a photo with your webcam")
            camera_image = st.camera_input("Take a picture")
            
            if camera_image is not None:
                image = Image.open(camera_image)
                frame = np.array(image)
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                
                with st.spinner("Drishti is analyzing..."):
                    objects = object_detector.detect_objects(frame)
                    text = text_reader.extract_text(frame)
                with col2:
                    st.subheader("Analysis Results")
                    
                    if objects:
                        st.success("🎯 Objects Detected:")
                        for obj in objects:
                            st.write(f"• {obj}")
                    else:
                        st.info("🔍 No prominent objects detected")
                    
                    if text:
                        st.success("📖 Text Found:")
                        st.write(text)
                    else:
                        st.info("📝 No text detected")

    st.markdown("---")
    st.markdown("### About Drishti")
    st.write("""
    Drishti (Sanskrit for 'sight' or 'vision') is an AI-powered vision assistant that helps 
    describe the world around you. It can detect objects, read text, and provide audio descriptions.
    
    **Features:**
    - Object detection using computer vision
    - Text recognition (OCR)
    - Real-time audio narration
    - Web and desktop interfaces
    """)

if __name__ == "__main__":
    main()