import streamlit as st
import requests
from PIL import Image
import numpy as np
import cv2 
from models import segment_medical_image

st.set_page_config(page_title="MediScan AI+", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #0e1117; color: white; }
    .emergency { background-color: #ff4b4b; padding: 20px; border-radius: 10px; animation: blinker 1.5s linear infinite; }
    @keyframes blinker { 50% { opacity: 0.5; } }
    </style>
    """, unsafe_allow_html=True) 

st.title("🏥 MediScan AI+ | Professional Diagnostic Hub")

st.sidebar.header("Patient Data")
user_symptoms = st.sidebar.text_area("What are your symptoms?", key="patient_symptoms_input")
uploaded_file = st.sidebar.file_uploader("Upload Medical Scan", type=["jpg", "png"], key="scan_uploader")

st.sidebar.divider()
st.sidebar.subheader("💬 MediScan Assistant")
user_msg = st.sidebar.text_input("Ask me anything:", key="chat_input")
if user_msg:
    try:
        chat_res = requests.post(f"http://127.0.0.1:8000/chatbot?message={user_msg}").json()
        st.sidebar.info(chat_res['response'])
    except:
        st.sidebar.warning("Chatbot backend offline.")

if 'analyzed' not in st.session_state:
    st.session_state.analyzed = False

if st.sidebar.button("Analyze Now"):
    if user_symptoms:
        st.session_state.analyzed = True
        res = requests.post(f"http://127.0.0.1:8000/analyze?symptoms={user_symptoms}")
        st.session_state.data = res.json()
    else:
        st.warning("Please enter symptoms first.")

if st.session_state.analyzed:
    data = st.session_state.data
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Visual Analysis")
        if uploaded_file:
            file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
            opencv_image = cv2.imdecode(file_bytes, 1)
            
            if st.checkbox("✨ Apply AI Image Enhancement (GAN)"):
                enhanced = cv2.detailEnhance(opencv_image, sigma_s=15, sigma_r=0.15)
                st.image(enhanced, caption="Enhanced Detail", use_container_width=True, channels="BGR")
            else:
                st.image(opencv_image, caption="Original Scan", use_container_width=True, channels="BGR")
            
            temp_path = "uploads/temp_scan.png"
            cv2.imwrite(temp_path, opencv_image)
            segmented_img = segment_medical_image(temp_path)
            if segmented_img is not None:
                st.subheader("AI Area Segmentation")
                st.image(segmented_img, caption="Segmentation", use_container_width=True)

    with col2:
        st.subheader("🔍 AI Report Analysis")
        st.info(data.get('detailed_description', "Analysis processing..."))
        
        if data['is_serious']:
            st.markdown(f"<div class='emergency'>🚨 CRITICAL: {data['severity_score']}% Severity</div>", unsafe_allow_html=True)
            st.subheader("👨‍⚕️ Immediate Medical Action")
            cola, colb = st.columns(2)
            with cola:
                doc_phone = "919999999999"
                st.link_button("💬 Chat with Doctor", f"https://wa.me/{doc_phone}?text=Emergency%20Alert")
            with colb:
                st.link_button("🎥 Video Consultation", "https://meet.google.com/new")

            scribe_res = requests.post(f"http://127.0.0.1:8000/generate_scribe?symptoms={user_symptoms}&severity={data['severity_score']}").json()
            st.code(scribe_res['soap_note'], language="markdown")
        else:
            st.success(f"Severity Score: {data['severity_score']}% (Stable)")
        
        st.write(f"**Recommendation:** {data['recommendation']}")
        st.progress(data['severity_score'] / 100)