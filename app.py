import streamlit as st
import cv2
import time
import tempfile
import numpy as np
import urllib.parse
from PIL import Image
from ultralytics import YOLO

SAVED_WHATSAPP_NUMBER = "923247156503"

st.set_page_config(page_title="AEGIS AI | Tactical Weapon Surveillance", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
    .stApp { background: radial-gradient(circle at top right, #0f172a, #020617); color: #f8fafc; }
    [data-testid="stSidebar"] { background-color: #0b1120; border-right: 1px solid #1e293b; }
    .hero-header {
        background: linear-gradient(90deg, rgba(15,23,42,0.95) 0%, rgba(30,41,59,0.75) 100%);
        border: 1px solid #334155; border-left: 5px solid #38bdf8;
        padding: 18px 24px; border-radius: 12px; margin-bottom: 20px;
    }
    .hero-title { font-size: 26px; font-weight: 800; color: #f8fafc; margin: 0; }
    .hero-sub { font-size: 14px; color: #94a3b8; margin-top: 4px; }
    .status-safe { background: rgba(16,185,129,0.15); border: 1px solid #10b981; color: #34d399; padding: 12px; border-radius: 8px; font-weight: 700; text-align: center; }
    .status-danger { background: rgba(239,68,68,0.2); border: 2px solid #ef4444; color: #fca5a5; padding: 12px; border-radius: 8px; font-weight: 800; text-align: center; box-shadow: 0 0 18px rgba(239,68,68,0.5); }
    .wa-btn { display: block; width: 100%; background-color: #25D366; color: #020617 !important; text-align: center; padding: 12px; border-radius: 8px; font-weight: 800; text-decoration: none; margin-top: 10px; }
</style>
""", unsafe_allow_html=True)

def play_browser_siren():
    siren_js = """
    <script>
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        for (let i = 0; i < 4; i++) {
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'sawtooth';
            osc.frequency.setValueAtTime(950, ctx.currentTime + i * 0.35);
            osc.frequency.linearRampToValueAtTime(1450, ctx.currentTime + i * 0.35 + 0.25);
            gain.gain.setValueAtTime(0.3, ctx.currentTime + i * 0.35);
            osc.connect(gain); gain.connect(ctx.destination);
            osc.start(ctx.currentTime + i * 0.35);
            osc.stop(ctx.currentTime + i * 0.35 + 0.3);
        }
    </script>
    """
    st.components.v1.html(siren_js, height=0)

st.markdown("""
<div class="hero-header">
    <div class="hero-title">🛡️ AEGIS AI — TACTICAL WEAPON SURVEILLANCE</div>
    <div class="hero-sub">Cloud Neural Threat Detection (YOLOv8) • Browser Acoustic Siren • Instant WhatsApp Dispatch</div>
</div>
""", unsafe_allow_html=True)

@st.cache_resource
def load_model():
    return YOLO("best.pt")

model = load_model()

with st.sidebar:
    st.markdown("### 🎛️ COMMAND CONTROLS")
    st.success(f"📱 Registered Target: **+{SAVED_WHATSAPP_NUMBER}**")
    input_mode = st.radio("📡 Surveillance Source:", ["📸 Live Camera Snapshot", "🖼️ Upload Image", "🎞️ Upload Video"])
    conf_threshold = st.slider("🎯 Confidence Threshold", 0.30, 0.95, 0.60, 0.05)
    enable_alarm = st.toggle("🔊 Browser Siren Alarm", value=True)
    st.markdown("---")
    st.caption("⚡ Engine: YOLOv8n | Accuracy: 88.7% mAP@50")

def analyze_image(pil_img):
    img_np = np.array(pil_img.convert("RGB"))
    img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    start_t = time.time()
    results = model(img_bgr, conf=conf_threshold, imgsz=640, verbose=False)
    infer_ms = (time.time() - start_t) * 1000
    annotated_rgb = cv2.cvtColor(results[0].plot(), cv2.COLOR_BGR2RGB)
    return annotated_rgb, results[0].boxes, infer_ms

col_main, col_alert = st.columns([2, 1])
boxes, res_img = [], None

with col_main:
    st.markdown(f"#### {input_mode}")
    if input_mode == "📸 Live Camera Snapshot":
        cam_photo = st.camera_input("Capture live photo from camera")
        if cam_photo:
            res_img, boxes, speed = analyze_image(Image.open(cam_photo))
            st.image(res_img, caption=f"Processed in {speed:.1f} ms", use_container_width=True)
    elif input_mode == "🖼️ Upload Image":
        up_img = st.file_uploader("Upload image to scan", type=["jpg", "jpeg", "png", "webp"])
        if up_img:
            res_img, boxes, speed = analyze_image(Image.open(up_img))
            st.image(res_img, caption=f"Processed in {speed:.1f} ms", use_container_width=True)
    elif input_mode == "🎞️ Upload Video":
        up_vid = st.file_uploader("Upload video to scan", type=["mp4", "avi", "mov"])
        if up_vid:
            tfile = tempfile.NamedTemporaryFile(delete=False)
            tfile.write(up_vid.read())
            cap = cv2.VideoCapture(tfile.name)
            stframe = st.empty()
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                results = model(frame, conf=conf_threshold, imgsz=480, verbose=False)
                ann = cv2.cvtColor(results[0].plot(), cv2.COLOR_BGR2RGB)
                stframe.image(ann, use_container_width=True)
                if len(results[0].boxes) > 0 and len(boxes) == 0:
                    boxes, res_img = results[0].boxes, ann
            cap.release()

with col_alert:
    st.markdown("#### 🚨 THREAT INTELLIGENCE & DISPATCH")
    if len(boxes) > 0:
        box = boxes[0]
        weapon_name = model.names[int(box.cls[0])].upper()
        conf_val = float(box.conf[0]) * 100
        st.markdown(f'<div class="status-danger">🚨 THREAT DETECTED: {weapon_name} ({conf_val:.1f}%)</div>', unsafe_allow_html=True)
        if enable_alarm:
            play_browser_siren()
        if res_img is not None:
            st.markdown("<br>", unsafe_allow_html=True)
            st.image(res_img, caption="Captured Evidence", use_container_width=True)
            Image.fromarray(res_img).save("evidence.jpg")
            with open("evidence.jpg", "rb") as f:
                st.download_button("📥 Download Evidence", f, file_name=f"threat_{weapon_name}.jpg", mime="image/jpeg", use_container_width=True)
            wa_msg = urllib.parse.quote(f"🚨 *AEGIS SECURITY ALERT* 🚨\nWeapon Detected: *{weapon_name}*\nConfidence: *{conf_val:.1f}%*\nTime: {time.strftime('%I:%M:%S %p')}")
                        st.markdown(f'<a href="https://whatsapp.com{SAVED_WHATSAPP_NUMBER}&text={wa_msg}" target="_blank" class="wa-btn">📲 SEND WHATSAPP ALERT NOW</a>', unsafe_allow_html=True)

    else:
        st.markdown('<div class="status-safe">🛡️ PERIMETER SECURE — NO THREATS</div>', unsafe_allow_html=True)
