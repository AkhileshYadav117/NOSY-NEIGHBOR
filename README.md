# 🛡️ NOISY-NEIGHBOR
### AI-Powered Privacy Protection System using Computer Vision

> A real-time desktop privacy monitoring system that detects unauthorized observers using Computer Vision and automatically alerts the user to protect sensitive information.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-black?logo=flask)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green?logo=opencv)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Face%20Detection-orange)
![License](https://img.shields.io/badge/License-MIT-blue)

---

## 📖 Overview

**NOISY-NEIGHBOR** is an AI-powered privacy protection system designed to detect people looking at a user's screen in real time.

The application combines **MediaPipe Face Detection**, **OpenCV Human Detection**, and **Flask** to monitor the webcam continuously. Whenever an unauthorized person is detected near the user, the system immediately raises an alert and can activate a fullscreen privacy overlay to protect confidential information.

This project demonstrates practical applications of **Computer Vision**, **Machine Learning**, **Real-Time Video Processing**, and **Web Development**.

---

# ✨ Features

- 👤 Real-time Face Detection
- 🚶 Human Body Detection
- 🧠 Threat Level Classification
- 📊 Live Detection Dashboard
- 📷 Real-time Webcam Streaming
- ⚡ Fast Frame Processing
- 🔒 Automatic Privacy Protection
- 🛡️ Fullscreen Privacy Overlay
- 🔊 Audio Alert System
- 🌞 Adaptive Lighting Correction (CLAHE)
- 🎯 False Positive Reduction
- 🌐 Flask-based Web Interface

---

# 🧠 Threat Detection Logic

The system classifies activity into three security levels.

| Threat Level | Description |
|--------------|-------------|
| 🟢 Safe | Only the authenticated user is present. |
| 🟡 Suspicious | Additional body detected near the user. |
| 🔴 High Risk | Multiple faces detected or multiple people around the user. |

---

# 🏗️ Project Architecture

```
Webcam
   │
   ▼
OpenCV Video Capture
   │
   ▼
Frame Preprocessing
   │
   ▼
MediaPipe Face Detection
   │
   ├────────► Face Count
   │
OpenCV HOG Person Detection
   │
   ├────────► Person Count
   │
   ▼
Threat Evaluation Engine
   │
   ▼
Flask Backend API
   │
   ▼
Web Dashboard
```

---

# 🛠️ Tech Stack

## Programming Language

- Python

## Backend

- Flask

## Computer Vision

- OpenCV
- MediaPipe

## Machine Learning

- MediaPipe Face Detection

## Frontend

- HTML
- CSS
- JavaScript

---

# 📂 Project Structure

```
NOISY-NEIGHBOR/
│
├── app.py
├── face_detector.py
├── background_guard.py
├── templates/
│     └── index.html
├── static/
│     ├── css/
│     ├── js/
│     └── images/
├── requirements.txt
├── README.md
└── LICENSE
```

---

# ⚙️ Installation

## Clone Repository

```bash
git clone https://github.com/AkhileshYadav117/NOISY-NEIGHBOR.git
```

```bash
cd NOISY-NEIGHBOR
```

---

## Create Virtual Environment

```bash
python -m venv venv
```

Windows

```bash
venv\Scripts\activate
```

Linux / Mac

```bash
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Run the Project

```bash
python app.py
```

Open

```
http://127.0.0.1:5000
```

---

# 📊 Detection Pipeline

```
Camera
   │
   ▼
Image Enhancement
   │
   ▼
Face Detection
   │
   ▼
Body Detection
   │
   ▼
Threat Analysis
   │
   ▼
Dashboard Update
   │
   ▼
Privacy Alert
```

---

# 🤝 Contributing

Contributions are welcome.

1. Fork the repository

2. Create a feature branch

```
git checkout -b feature-name
```

3. Commit your changes

```
git commit -m "Added new feature"
```

4. Push

```
git push origin feature-name
```

5. Create a Pull Request

---

# 📄 License

This project is licensed under the MIT License.

---

⭐ If you found this project useful, consider giving it a Star.
