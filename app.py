from flask import Flask, render_template, Response, jsonify
import cv2
import threading
import time
from face_detector import count_faces

app = Flask(__name__)

def open_camera():
    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cam.isOpened():
        cam = cv2.VideoCapture(0, cv2.CAP_MSMF)
    if not cam.isOpened():
        cam = cv2.VideoCapture(0)

    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cam.set(cv2.CAP_PROP_FPS, 30)

    # warmup
    for _ in range(15):
        cam.read()
        time.sleep(0.03)
    return cam

camera = open_camera()
if not camera.isOpened():
    raise RuntimeError("Camera could not be opened. Close other apps using camera and retry.")

latest_frame = None
latest_faces = 0
latest_persons = 0
latest_conf = 0
latest_threat = 0
lock = threading.Lock()

def camera_loop():
    global latest_frame, latest_faces, latest_persons, latest_conf, latest_threat
    while True:
        ok, frame = camera.read()
        if not ok or frame is None:
            time.sleep(0.05)
            continue

        faces, persons, conf, threat = count_faces(frame)

        with lock:
            latest_frame = frame
            latest_faces = faces
            latest_persons = persons
            latest_conf = conf
            latest_threat = threat

        time.sleep(0.01)

threading.Thread(target=camera_loop, daemon=True).start()

def generate_frames():
    while True:
        with lock:
            frame = None if latest_frame is None else latest_frame.copy()

        if frame is None:
            time.sleep(0.05)
            continue

        ok, buffer = cv2.imencode(".jpg", frame)
        if not ok:
            continue

        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n")

        time.sleep(0.03)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/video")
def video():
    return Response(generate_frames(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/status")
def status():
    with lock:
        return jsonify({
            "faces": latest_faces,
            "persons": latest_persons,
            "confidence": latest_conf,
            "threat": latest_threat
        })

if __name__ == "__main__":
    # LAN enabled + avoid double-start camera
    app.run(host="0.0.0.0", port=5000, debug=True, threaded=True, use_reloader=False)
