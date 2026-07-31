import cv2
import mediapipe as mp
import tkinter as tk
import threading
import time
import winsound

# ---------------- SETTINGS ----------------
THREAT_SECONDS = 1.0       # must persist this long before overlay
MIN_FACE_CONF = 0.55
CAM_INDEX = 0

# ---------------- Face Detector (MediaPipe) ----------------
mp_face = mp.solutions.face_detection
face_detector = mp_face.FaceDetection(model_selection=1, min_detection_confidence=MIN_FACE_CONF)

# ---------------- Body Detector (HOG) ----------------
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

# ---------------- Camera (Windows stable) ----------------
cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_DSHOW)
if not cap.isOpened():
    cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_MSMF)
if not cap.isOpened():
    cap = cv2.VideoCapture(CAM_INDEX)

# Warm-up
for _ in range(15):
    cap.read()
    time.sleep(0.03)

# ---------------- GLOBAL STATE ----------------
alert_active = False
threat_start = None

# Person smoothing to avoid hand-only triggers
_persons_stable = 0
_persons_last_change = time.time()

def beep_once():
    try:
        winsound.Beep(900, 300)
    except:
        pass

def overlay_ui():
    """Fullscreen privacy overlay."""
    global alert_active

    root = tk.Tk()
    root.title("Nosy Neighbor - Privacy Shield")
    root.attributes("-fullscreen", True)
    root.attributes("-topmost", True)
    root.configure(bg="black")
    root.attributes("-alpha", 0.92)  # set to 1.0 if transparency causes issues

    title = tk.Label(
        root, text="🔐 PRIVACY MODE ACTIVATED",
        fg="#ff4d4d", bg="black",
        font=("Segoe UI", 36, "bold")
    )
    title.pack(pady=40)

    msg = tk.Label(
        root,
        text="⚠️ Unauthorized observer detected\nPlease move away or close the screen",
        fg="white", bg="black",
        font=("Segoe UI", 20)
    )
    msg.pack()

    hint = tk.Label(
        root, text="Press ESC to exit overlay (demo only)",
        fg="#aaaaaa", bg="black",
        font=("Segoe UI", 12)
    )
    hint.pack(pady=25)

    def exit_overlay(event=None):
        global alert_active
        alert_active = False
        root.destroy()

    root.bind("<Escape>", exit_overlay)

    while True:
        if not alert_active:
            break
        root.update()
        time.sleep(0.02)

    try:
        root.destroy()
    except:
        pass

def auto_exposure_fix(bgr):
    """CLAHE to reduce glare/lighting issues."""
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l2 = clahe.apply(l)
    lab2 = cv2.merge((l2, a, b))
    return cv2.cvtColor(lab2, cv2.COLOR_LAB2BGR)

def detect_faces(bgr):
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    results = face_detector.process(rgb)
    return 0 if not results.detections else len(results.detections)

def detect_bodies(bgr):
    """
    Body-like detection with filters to avoid hand-only:
    - min size
    - tall aspect ratio
    - ROI (middle/top)
    - persistence smoothing (~0.9s)
    """
    global _persons_stable, _persons_last_change

    frame = cv2.resize(bgr, (640, 480))
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    rects, _ = hog.detectMultiScale(
        gray, winStride=(8, 8), padding=(8, 8), scale=1.05
    )

    H, W = frame.shape[:2]
    ROI_X1 = int(W * 0.20)
    ROI_X2 = int(W * 0.80)
    ROI_Y1 = int(H * 0.05)
    ROI_Y2 = int(H * 0.88)

    persons_raw = 0

    for (x, y, w, h) in rects:
        if h < 170 or w < 65:
            continue

        ratio = h / float(w)
        if ratio < 1.7 or ratio > 4.3:
            continue

        cx = x + w / 2
        cy = y + h / 2
        if not (ROI_X1 <= cx <= ROI_X2 and ROI_Y1 <= cy <= ROI_Y2):
            continue

        persons_raw += 1

    now = time.time()
    if persons_raw != _persons_stable:
        if now - _persons_last_change >= 0.9:
            _persons_stable = persons_raw
            _persons_last_change = now
    else:
        _persons_last_change = now

    return _persons_stable

def compute_threat(faces, persons):
    # High risk if: 2 faces OR (1 face + 2 bodies)
    if faces >= 2 or (faces >= 1 and persons >= 2):
        return 2
    # Suspicious if: bodies suggest another person nearby
    if persons >= 2:
        return 1
    return 0

def main():
    global alert_active, threat_start

    print("✅ Background Guard Running (Face + Body + Glare Fix)")
    print("➡️ Stop Flask before running this (camera cannot be shared).")
    print("➡️ Press CTRL+C to stop.\n")

    overlay_started = False
    beeped = False

    while True:
        ok, frame = cap.read()
        if not ok or frame is None:
            time.sleep(0.05)
            continue

        frame = auto_exposure_fix(frame)

        faces = detect_faces(frame)
        persons = detect_bodies(frame)
        threat = compute_threat(faces, persons)

        now = time.time()

        if threat == 2:
            if threat_start is None:
                threat_start = now

            if (now - threat_start) >= THREAT_SECONDS:
                if not alert_active:
                    alert_active = True
                    overlay_started = False
                    beeped = False

                if alert_active and not overlay_started:
                    overlay_started = True
                    threading.Thread(target=overlay_ui, daemon=True).start()

                if alert_active and not beeped:
                    beeped = True
                    threading.Thread(target=beep_once, daemon=True).start()
        else:
            threat_start = None
            alert_active = False
            overlay_started = False
            beeped = False

        time.sleep(0.08)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        try:
            cap.release()
        except:
            pass
