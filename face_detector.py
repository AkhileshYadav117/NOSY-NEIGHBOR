import cv2
import mediapipe as mp
import time

# ---------------- Face detector (MediaPipe) ----------------
mp_face = mp.solutions.face_detection
# model_selection=1 is a bit better for farther faces
_face = mp_face.FaceDetection(model_selection=1, min_detection_confidence=0.55)

# ---------------- Body detector (OpenCV HOG) ----------------
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

# ---------------- Smoothing / persistence ----------------
_last_faces = 0
_last_face_change = time.time()

_persons_stable = 0
_persons_last_change = time.time()

_last_conf = 0

def _auto_exposure_fix(bgr):
    """
    Helps in bright light/glare by improving contrast (CLAHE on L channel).
    """
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l2 = clahe.apply(l)
    lab2 = cv2.merge((l2, a, b))
    return cv2.cvtColor(lab2, cv2.COLOR_LAB2BGR)

def _detect_faces(bgr):
    """
    Returns (face_count, confidence_percent)
    confidence is derived from mediapipe detection score(s).
    """
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    results = _face.process(rgb)
    detections = results.detections if results.detections else []

    scores = []
    for d in detections:
        if d.score:
            scores.append(float(d.score[0]))
    scores.sort(reverse=True)

    face_count = len(detections)
    if len(scores) >= 2:
        conf = int(((scores[0] + scores[1]) / 2) * 100)
    elif len(scores) == 1:
        conf = int(scores[0] * 100)
    else:
        conf = 0

    return face_count, conf

def _detect_bodies(bgr):
    """
    Returns body-like 'person' count, with filters to avoid hands/arms:
    - minimum size
    - tall aspect ratio
    - ROI (middle/top)
    - persistence (~0.9s)
    """
    global _persons_stable, _persons_last_change

    frame = cv2.resize(bgr, (640, 480))
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    rects, _ = hog.detectMultiScale(
        gray,
        winStride=(8, 8),
        padding=(8, 8),
        scale=1.05
    )

    H, W = frame.shape[:2]

    # Behind/around screen region (reduce hands near bottom/edges)
    ROI_X1 = int(W * 0.20)
    ROI_X2 = int(W * 0.80)
    ROI_Y1 = int(H * 0.05)
    ROI_Y2 = int(H * 0.88)

    persons_raw = 0

    for (x, y, w, h) in rects:
        # Size filter (hands/arms typically small)
        if h < 170 or w < 65:
            continue

        # Aspect ratio filter (body is tall)
        ratio = h / float(w)
        if ratio < 1.7 or ratio > 4.3:
            continue

        # Center inside ROI
        cx = x + w / 2
        cy = y + h / 2
        if not (ROI_X1 <= cx <= ROI_X2 and ROI_Y1 <= cy <= ROI_Y2):
            continue

        persons_raw += 1

    # Persistence to avoid false trigger on momentary motion
    now = time.time()
    if persons_raw != _persons_stable:
        if now - _persons_last_change >= 0.9:
            _persons_stable = persons_raw
            _persons_last_change = now
    else:
        _persons_last_change = now

    return _persons_stable

def get_threat_state(frame):
    """
    Returns: faces, persons, confidence, threat
    threat:
      0 = SAFE
      1 = SUSPICIOUS (likely another person nearby)
      2 = HIGH RISK (confirm: 2 faces OR 1 face + 2 bodies)
    """
    global _last_faces, _last_face_change, _last_conf

    # Preprocess for glare/lighting
    frame = _auto_exposure_fix(frame)
    frame = cv2.resize(frame, (640, 480))

    faces_raw, conf = _detect_faces(frame)
    persons = _detect_bodies(frame)

    # Face persistence smoothing (anti-flicker)
    now = time.time()
    if faces_raw != _last_faces:
        if now - _last_face_change >= 0.6:
            _last_faces = faces_raw
            _last_face_change = now
    else:
        _last_face_change = now

    _last_conf = conf

    faces = _last_faces

    # Combined logic:
    # - If two faces: HIGH RISK
    # - If your face + another body: HIGH RISK
    # - If bodies >= 2: suspicious (someone behind but face not visible)
    if faces >= 2 or (faces >= 1 and persons >= 2):
        threat = 2
    elif persons >= 2:
        threat = 1
    else:
        threat = 0

    return faces, persons, _last_conf, threat

# Backward-compatible name your app uses
def count_faces(frame):
    return get_threat_state(frame)
