import streamlit as st
import cv2
import time
import threading
import winsound
import pywhatkit as kit
from ultralytics import YOLO

# ==============================================================
# 🔒 AAPKA SAVED WHATSAPP NUMBER
SAVED_WHATSAPP_NUMBER = "+923247156503"
# ==============================================================

st.set_page_config(
    page_title="AEGIS AI | Tactical Weapon Surveillance",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ================= PREMIUM CYBER-SECURITY UI =================
st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at top right, #0f172a, #020617);
        color: #f8fafc;
    }
    [data-testid="stSidebar"] {
        background-color: #0b1120;
        border-right: 1px solid #1e293b;
    }
    .hero-header {
        background: linear-gradient(90deg, rgba(15,23,42,0.95) 0%, rgba(30,41,59,0.75) 100%);
        border: 1px solid #334155;
        border-left: 5px solid #38bdf8;
        padding: 18px 24px;
        border-radius: 12px;
        margin-bottom: 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    }
    .hero-title { font-size: 26px; font-weight: 800; color: #f8fafc; margin: 0; }
    .hero-sub { font-size: 14px; color: #94a3b8; margin-top: 4px; }
    .metric-card {
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid #1e293b;
        border-radius: 10px;
        padding: 14px;
        text-align: center;
    }
    .metric-label { font-size: 12px; text-transform: uppercase; color: #94a3b8; }
    .metric-val { font-size: 22px; font-weight: 700; color: #38bdf8; margin-top: 4px; }
    .status-safe {
        background: rgba(16, 185, 129, 0.15);
        border: 1px solid #10b981;
        color: #34d399;
        padding: 12px;
        border-radius: 8px;
        font-weight: 700;
        text-align: center;
    }
    .status-danger {
        background: rgba(239, 68, 68, 0.2);
        border: 2px solid #ef4444;
        color: #fca5a5;
        padding: 12px;
        border-radius: 8px;
        font-weight: 800;
        text-align: center;
        box-shadow: 0 0 18px rgba(239, 68, 68, 0.5);
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-header">
    <div class="hero-title">🛡️ AEGIS AI — REAL-TIME WEAPON DETECTION SYSTEM</div>
    <div class="hero-sub">Live Laptop Camera Surveillance • Instant Speaker Alarm • Automated WhatsApp Screenshot Dispatch</div>
</div>
""", unsafe_allow_html=True)

# ================= LOAD TRAINED MODEL =================
@st.cache_resource
def load_model():
    return YOLO("best.pt")

model = load_model()

# ================= SIDEBAR =================
with st.sidebar:
    st.markdown("### 🎛️ SECURITY CONTROLS")
    st.markdown(f"""
    <div style="background:#0f172a; border:1px solid #1e293b; padding:12px; border-radius:8px; margin-bottom:15px;">
        <div style="font-size:11px; color:#94a3b8; text-transform:uppercase;">Saved Alert WhatsApp Number</div>
        <div style="font-size:16px; font-weight:700; color:#34d399; margin-top:3px;">📱 {SAVED_WHATSAPP_NUMBER}</div>
    </div>
    """, unsafe_allow_html=True)

    conf_threshold = st.slider("🎯 Detection Confidence", 0.30, 0.95, 0.65, 0.05)
    cooldown_seconds = st.number_input("⏳ Alert Cooldown (Seconds)", 15, 300, 45)
    enable_alarm = st.toggle("🔊 Computer Alarm Sound", value=True)
    enable_whatsapp = st.toggle("📲 Auto WhatsApp Screenshot", value=True)
    st.markdown("---")
    st.caption("⚡ Model: YOLOv8n | Accuracy: 88.7% mAP@50")

# ================= AUTOMATIC ALARM + WHATSAPP FUNCTION =================
def trigger_alarm_and_whatsapp(img_path, weapon_name, conf_score):
    try:
        # 1. Foran Computer Alarm Bajayein
        if enable_alarm:
            for _ in range(5):
                winsound.Beep(2500, 400)

        # 2. Khud-ba-khud WhatsApp par Screenshot + Alert Bhejein
        if enable_whatsapp:
            caption = (
                f"🚨 *SECURITY ALERT!* 🚨\n"
                f"Harmful Object Detected: *{weapon_name.upper()}*\n"
                f"Confidence: *{conf_score:.1f}%*\n"
                f"Time: {time.strftime('%I:%M:%S %p')}"
            )
            kit.sendwhats_image(
                receiver=SAVED_WHATSAPP_NUMBER,
                img_path=img_path,
                caption=caption,
                wait_time=12,
                tab_close=True
            )
    except Exception as e:
        print(f"Alert Error: {e}")

# ================= TOP METRICS =================
m1, m2, m3, m4 = st.columns(4)
fps_box = m1.empty()
alert_box = m2.empty()
conf_box = m3.empty()
state_box = m4.empty()

fps_box.markdown('<div class="metric-card"><div class="metric-label">Live Speed</div><div class="metric-val">0 FPS</div></div>', unsafe_allow_html=True)
alert_box.markdown('<div class="metric-card"><div class="metric-label">Alerts Sent</div><div class="metric-val">0</div></div>', unsafe_allow_html=True)
conf_box.markdown(f'<div class="metric-card"><div class="metric-label">Sensitivity</div><div class="metric-val">{int(conf_threshold*100)}%</div></div>', unsafe_allow_html=True)
state_box.markdown('<div class="metric-card"><div class="metric-label">System Status</div><div class="metric-val" style="color:#94a3b8;">STANDBY</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ================= LIVE CAMERA & EVIDENCE PANEL =================
col_cam, col_ev = st.columns([2.2, 1])

with col_cam:
    st.markdown("#### 📹 LIVE LAPTOP CAMERA FEED")
    run_camera = st.toggle("⚡ START / STOP CAMERA", value=False)
    frame_placeholder = st.empty()

with col_ev:
    st.markdown("#### 🚨 CAPTURED EVIDENCE")
    status_banner = st.empty()
    status_banner.markdown('<div class="status-safe">🟢 SYSTEM READY — CAMERA OFF</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    evidence_img = st.empty()
    evidence_log = st.empty()

if run_camera:
    cap = cv2.VideoCapture(0)
    last_alert_time = 0
    total_alerts = 0

    if not cap.isOpened():
        st.error("❌ Laptop camera open nahi ho saka!")
    else:
        state_box.markdown('<div class="metric-card"><div class="metric-label">System Status</div><div class="metric-val" style="color:#34d399;">ACTIVE</div></div>', unsafe_allow_html=True)
        
        while run_camera:
            start_t = time.time()
            ret, frame = cap.read()
            if not ret:
                break

            results = model(frame, conf=conf_threshold, imgsz=480, verbose=False)
            annotated_frame = results[0].plot()
            boxes = results[0].boxes

            if len(boxes) > 0:
                box = boxes[0]
                cls_id = int(box.cls[0])
                conf_val = float(box.conf[0]) * 100
                detected_weapon = model.names[cls_id]

                status_banner.markdown(f'<div class="status-danger">🚨 THREAT DETECTED: {detected_weapon.upper()} ({conf_val:.1f}%)</div>', unsafe_allow_html=True)

                current_time = time.time()
                if (current_time - last_alert_time) > cooldown_seconds:
                    last_alert_time = current_time
                    total_alerts += 1

                    # Screenshot save karein
                    screenshot_file = f"threat_{detected_weapon}_{int(current_time)}.jpg"
                    cv2.imwrite(screenshot_file, annotated_frame)

                    # UI par screenshot dikhayein
                    ev_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
                    evidence_img.image(ev_rgb, use_container_width=True)
                    evidence_log.error(f"🕒 **{detected_weapon.upper()}** detected at **{time.strftime('%I:%M:%S %p')}** — Alarm & WhatsApp triggered!")

                    alert_box.markdown(f'<div class="metric-card"><div class="metric-label">Alerts Sent</div><div class="metric-val" style="color:#ef4444;">{total_alerts}</div></div>', unsafe_allow_html=True)

                    # Background mein Alarm aur WhatsApp bhejein
                    threading.Thread(
                        target=trigger_alarm_and_whatsapp,
                        args=(screenshot_file, detected_weapon, conf_val),
                        daemon=True
                    ).start()
            else:
                status_banner.markdown('<div class="status-safe">🛡️ AREA SECURE — NO THREAT DETECTED</div>', unsafe_allow_html=True)

            fps = 1.0 / max(time.time() - start_t, 0.001)
            fps_box.markdown(f'<div class="metric-card"><div class="metric-label">Live Speed</div><div class="metric-val">{fps:.0f} FPS</div></div>', unsafe_allow_html=True)

            frame_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
            frame_placeholder.image(frame_rgb, channels="RGB", use_container_width=True)

        cap.release()
else:
    frame_placeholder.info("👆 Upar **'START / STOP CAMERA'** button ko ON karein.")
