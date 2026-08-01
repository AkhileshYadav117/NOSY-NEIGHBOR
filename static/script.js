let threatStart = null;
const THREAT_MS = 1000; // confirm for 1 second
let alarmPlayed = false;
let privacyMode = false;

let audioCtx = null;
let soundEnabled = false;

function initAudio() {
  if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  if (audioCtx.state === "suspended") audioCtx.resume();
  soundEnabled = true;

  const hint = document.getElementById("soundHint");
  if (hint) hint.innerText = "Sound is ON ✅";
}

function playAlarm() {
  if (!soundEnabled || !audioCtx) return;

  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();

  osc.type = "square";
  osc.frequency.value = 900;
  gain.gain.value = 0.25;

  osc.connect(gain);
  gain.connect(audioCtx.destination);

  osc.start();
  setTimeout(() => osc.stop(), 500);
}

function setRiskUI(level, confidence) {
  const statusBox = document.getElementById("statusBox");
  const statusText = document.getElementById("statusText");
  const riskText = document.getElementById("riskText");
  const meterFill = document.getElementById("meterFill");

  statusBox.classList.remove("safe", "warn", "alert");
  riskText.classList.remove("safe", "warn", "alert");
  meterFill.classList.remove("safe", "warn", "alert");

  if (level === "SAFE") {
    statusBox.classList.add("safe");
    riskText.classList.add("safe");
    meterFill.classList.add("safe");
    statusText.innerText = "SAFE";
    riskText.innerText = "SAFE";
    meterFill.style.width = "10%";
  } else if (level === "SUSPICIOUS") {
    statusBox.classList.add("warn");
    riskText.classList.add("warn");
    meterFill.classList.add("warn");
    statusText.innerText = "VERIFYING...";
    riskText.innerText = "SUSPICIOUS";
    meterFill.style.width = Math.max(35, Math.min(70, confidence)) + "%";
  } else {
    statusBox.classList.add("alert");
    riskText.classList.add("alert");
    meterFill.classList.add("alert");
    statusText.innerText = "ALERT";
    riskText.innerText = "HIGH RISK";
    meterFill.style.width = Math.max(70, confidence) + "%";
  }
}

function enterPrivacyMode() {
  if (privacyMode) return;
  privacyMode = true;

  const img = document.getElementById("videoFeed");
  const canvas = document.getElementById("freezeCanvas");
  const overlay = document.getElementById("privacyOverlay");
  const flash = document.getElementById("flashOverlay");
  const screen = document.getElementById("screen");

  const w = img.naturalWidth || 640;
  const h = img.naturalHeight || 480;

  canvas.width = w;
  canvas.height = h;

  try {
    const ctx = canvas.getContext("2d");
    ctx.drawImage(img, 0, 0, w, h);
    canvas.style.display = "block";
    img.style.visibility = "hidden";
  } catch (e) {
    img.style.visibility = "visible";
    screen.classList.add("blur");
  }

  overlay.style.display = "flex";
  flash.classList.add("flash-on");
}

function exitPrivacyMode() {
  privacyMode = false;

  const img = document.getElementById("videoFeed");
  const canvas = document.getElementById("freezeCanvas");
  const overlay = document.getElementById("privacyOverlay");
  const flash = document.getElementById("flashOverlay");
  const screen = document.getElementById("screen");

  canvas.style.display = "none";
  img.style.visibility = "visible";
  overlay.style.display = "none";
  flash.classList.remove("flash-on");
  screen.classList.remove("blur");
}

window.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("enableSoundBtn");
  if (btn) {
    btn.addEventListener("click", () => {
      initAudio();
      btn.innerText = "🔊 Sound Enabled";
      btn.disabled = true;
      btn.style.opacity = "0.7";
    });
  }
});

setInterval(() => {
  fetch("/status")
    .then((r) => r.json())
    .then((data) => {
      const faceCount = document.getElementById("faceCount");
      const confidenceText = document.getElementById("confidenceText");
      const personsText = document.getElementById("personsText");

      const faces = data.faces ?? 0;
      const persons = data.persons ?? 0;
      const conf = data.confidence ?? 0;
      const threat = data.threat ?? 0;

      faceCount.innerText = "Faces: " + faces;
      if (personsText) personsText.innerText = "Persons: " + persons;
      confidenceText.innerText = "Confidence: " + conf + "%";

      const now = Date.now();

      // Threat logic from backend:
      // 0 SAFE, 1 SUSPICIOUS, 2 HIGH RISK
      if (threat === 2) {
        if (threatStart === null) threatStart = now;

        if (now - threatStart >= THREAT_MS) {
          setRiskUI("ALERT", conf);
          enterPrivacyMode();

          if (!alarmPlayed) {
            alarmPlayed = true;
            playAlarm();
          }
        } else {
          setRiskUI("SUSPICIOUS", conf);
          exitPrivacyMode();
        }
      } else if (threat === 1) {
        threatStart = null;
        alarmPlayed = false;
        setRiskUI("SUSPICIOUS", conf);
        exitPrivacyMode();
      } else {
        threatStart = null;
        alarmPlayed = false;
        setRiskUI("SAFE", conf);
        exitPrivacyMode();
      }
    })
    .catch(console.error);
}, 300);
