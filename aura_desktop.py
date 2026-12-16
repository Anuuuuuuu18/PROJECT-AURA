"""AURA desktop companion shell — local-first Windows control centre."""
from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QLineEdit, QMainWindow, QMessageBox, QPushButton, QScrollArea,
    QStackedWidget, QTextEdit, QVBoxLayout, QWidget,
)

ROOT = Path(__file__).resolve().parent
DB = ROOT / "aura_memory.db"
SETTINGS = ROOT / "aura_settings.json"
STYLE = """
QWidget { background:#0c0b12; color:#f4edf5; font-family:'Segoe UI'; font-size:14px; }
QFrame#Panel { background:#15121d; border:1px solid #302337; border-radius:16px; }
QLabel#Muted { color:#a99eae; }
QLabel#Title { font-size:30px; font-weight:700; }
QLabel#Eyebrow { color:#e6a8ca; font-size:11px; font-weight:700; letter-spacing:2px; }
QPushButton { background:#28202e; border:1px solid #49364d; border-radius:10px; padding:11px 16px; }
QPushButton:hover { background:#38283d; border-color:#d88db8; }
QPushButton#Primary { background:#c76c9c; color:#170d17; border:0; font-weight:700; }
QPushButton#Danger { background:#5a273b; border-color:#a84b70; }
QLineEdit, QTextEdit { background:#100e17; border:1px solid #3a2b40; border-radius:9px; padding:10px; }
QCheckBox { spacing:10px; }
QScrollArea { border:0; }
"""

def db_init():
    with sqlite3.connect(DB) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL, category TEXT NOT NULL, content TEXT NOT NULL
        )""")

class Panel(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("Panel")
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(20,18,20,18)
        self.box.setSpacing(12)

class AURA(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AURA — Adaptive Unified Reality Assistant")
        self.resize(1180, 780)
        self.process = None
        self.settings = self.load_settings()
        db_init()
        root = QWidget(); layout = QHBoxLayout(root); layout.setContentsMargins(18,18,18,18); layout.setSpacing(18)
        sidebar = QFrame(); sidebar.setObjectName("Panel"); sidebar.setFixedWidth(220)
        nav = QVBoxLayout(sidebar); nav.setContentsMargins(16,22,16,18)
        brand = QLabel("A U R A"); brand.setStyleSheet("font-size:25px;font-weight:800;color:#f0afd0;")
        nav.addWidget(brand); nav.addWidget(QLabel("ADAPTIVE DESKTOP COMPANION"))
        nav.addSpacing(25)
        self.stack = QStackedWidget()
        pages = [("Overview", self.overview_page()),("VoiceMind",self.voice_page()),("HandFlow",self.hand_page()),("Memory",self.memory_page()),("Safety & Privacy",self.safety_page()),("Settings",self.settings_page())]
        for i,(name,page) in enumerate(pages):
            b=QPushButton(name); b.setCursor(Qt.PointingHandCursor); b.clicked.connect(lambda checked=False,index=i:self.stack.setCurrentIndex(index)); nav.addWidget(b)
            self.stack.addWidget(page)
        nav.addStretch(); nav.addWidget(QLabel("LOCAL-FIRST • WINDOWS"))
        layout.addWidget(sidebar); layout.addWidget(self.stack,1); self.setCentralWidget(root)
        self.setStyleSheet(STYLE)
        self.refresh_timer=QTimer(self); self.refresh_timer.timeout.connect(self.refresh_status); self.refresh_timer.start(500)

    def load_settings(self):
        try: return json.loads(SETTINGS.read_text(encoding="utf-8"))
        except (OSError,ValueError): return {"voice":True,"camera":True,"confirm_live":True}

    def save_settings(self):
        SETTINGS.write_text(json.dumps(self.settings,indent=2),encoding="utf-8")

    def heading(self,kicker,title,subtitle):
        w=QWidget(); l=QVBoxLayout(w); l.setContentsMargins(0,0,0,8)
        a=QLabel(kicker.upper()); a.setObjectName("Eyebrow")
        b=QLabel(title); b.setObjectName("Title")
        c=QLabel(subtitle); c.setObjectName("Muted"); c.setWordWrap(True)
        l.addWidget(a); l.addWidget(b); l.addWidget(c); return w

    def overview_page(self):
        w=QWidget(); l=QVBoxLayout(w); l.setSpacing(16)
        l.addWidget(self.heading("Adaptive Unified Reality Assistant","Your space. Your flow.","A local-first companion for hands-free desktop interaction."))
        grid=QGridLayout()
        cards=[("HAND FLOW","Camera-based gesture recognition"),("VOICE MIND","Offline voice commands"),("WORKFLOW MEMORY","Private notes stored on this device"),("SAFETY GUARD","Dry-run by default • live mode requires consent")]
        for i,(title,desc) in enumerate(cards):
            p=Panel(); t=QLabel(title); t.setObjectName("Eyebrow"); d=QLabel(desc); d.setWordWrap(True); p.box.addWidget(t); p.box.addWidget(d); grid.addWidget(p,i//2,i%2)
        l.addLayout(grid)
        panel=Panel(); panel.box.addWidget(QLabel("CONTROL SESSION"))
        self.status=QLabel("AURA is idle"); self.status.setStyleSheet("font-size:20px;font-weight:700;color:#efb4d2;")
        self.status.setObjectName("Status"); panel.box.addWidget(self.status)
        row=QHBoxLayout(); self.start_button=QPushButton("Start Voice Assistant"); self.start_button.setObjectName("Primary"); self.start_button.clicked.connect(self.start_voice); self.gesture_button=QPushButton("Start Gesture + Voice"); self.gesture_button.clicked.connect(self.start_safe); self.stop_button=QPushButton("Stop session"); self.stop_button.setObjectName("Danger"); self.stop_button.clicked.connect(self.stop_session); row.addWidget(self.start_button); row.addWidget(self.gesture_button); row.addWidget(self.stop_button); panel.box.addLayout(row)
        l.addWidget(panel)
        info=QLabel("Start Voice Assistant for continuous listening without a webcam. Start Gesture + Voice to use the camera and hand controls. Safe mode never scrolls or moves the mouse."); info.setObjectName("Muted"); info.setWordWrap(True); l.addWidget(info); l.addStretch()
        return w

    def voice_page(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.heading("VOICE INTERACTION","VoiceMind","Offline speech recognition is the default. Cloud transcription is optional and is not enabled here."))
        p=Panel(); self.voice_check=QCheckBox("Enable microphone / offline voice commands"); self.voice_check.setChecked(self.settings.get("voice",True)); self.voice_check.stateChanged.connect(self.persist_checks); p.box.addWidget(self.voice_check)
        p.box.addWidget(QLabel("AURA speaking voice"))
        self.voice_gender=QComboBox(); self.voice_gender.addItems(["Female voice","Male voice"])
        self.voice_gender.setCurrentIndex(1 if self.settings.get("voice_gender","female")=="male" else 0)
        self.voice_gender.currentIndexChanged.connect(self.persist_checks); p.box.addWidget(self.voice_gender)
        voice_note=QLabel("AURA speaks confirmations and replies aloud. Available voices depend on the Windows speech voices installed on your PC."); voice_note.setObjectName("Muted"); voice_note.setWordWrap(True); p.box.addWidget(voice_note)
        l.addWidget(p); l.addStretch(); return w

    def hand_page(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.heading("GESTURE INTERACTION","HandFlow","AURA's existing MediaPipe engine recognises pointing, pinch, peace, fist and open-palm gestures."))
        p=Panel()
        for line in ["Pointing — cursor movement","Pinch — click","Peace — scroll","Hold fist — emergency pause","Hold open palm — resume"]:
            x=QLabel("✦  "+line); p.box.addWidget(x)
        camera_note=QLabel("Camera is required by the current gesture engine. Select the webcam with --camera when launching from the terminal."); camera_note.setObjectName("Muted"); camera_note.setWordWrap(True); p.box.addWidget(camera_note)
        l.addWidget(p); l.addStretch(); return w

    def memory_page(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.heading("PRIVATE LOCAL STORAGE","Workflow Memory","Save personal workflow notes on this device. AURA does not upload these notes."))
        self.memory_input=QLineEdit(); self.memory_input.setPlaceholderText("Write a reminder or workflow note…"); l.addWidget(self.memory_input)
        row=QHBoxLayout(); save=QPushButton("Save memory"); save.setObjectName("Primary"); save.clicked.connect(self.add_memory); clear=QPushButton("Delete all memories"); clear.setObjectName("Danger"); clear.clicked.connect(self.clear_memory); row.addWidget(save); row.addWidget(clear); l.addLayout(row)
        self.memory_list=QTextEdit(); self.memory_list.setReadOnly(True); l.addWidget(self.memory_list); self.refresh_memories(); return w

    def add_memory(self):
        value=self.memory_input.text().strip()
        if not value: return
        with sqlite3.connect(DB) as con: con.execute("INSERT INTO memories(created_at,category,content) VALUES(?,?,?)",(datetime.now().isoformat(timespec="seconds"),"note",value))
        self.memory_input.clear(); self.refresh_memories()

    def refresh_memories(self):
        if not hasattr(self,"memory_list"): return
        with sqlite3.connect(DB) as con: rows=con.execute("SELECT created_at,content FROM memories ORDER BY id DESC LIMIT 100").fetchall()
        self.memory_list.setPlainText("\n\n".join(f"{date}\n{content}" for date,content in rows) or "No saved memories yet.")

    def clear_memory(self):
        answer=QMessageBox.question(self,"Delete memories","Delete every locally saved AURA memory?",QMessageBox.Yes|QMessageBox.No)
        if answer==QMessageBox.Yes:
            with sqlite3.connect(DB) as con: con.execute("DELETE FROM memories")
            self.refresh_memories()

    def safety_page(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.heading("CONTROL & DATA","Safety and Privacy","AURA keeps gesture recognition on-device. Review these protections before enabling system control."))
        p=Panel()
        for line in ["Safe preview is the default.","Live control is not started by this dashboard.","The original controller starts live mode paused.","Voice commands are restricted to a small allowlist of actions.","OpenAI transcription is optional and requires an explicit command and API key.","Local workflow notes are stored in aura_memory.db."]:
            label=QLabel("•  "+line); label.setWordWrap(True); p.box.addWidget(label)
        l.addWidget(p); l.addStretch(); return w

    def settings_page(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.heading("PREFERENCES","Settings","Preferences are saved locally in aura_settings.json."))
        p=Panel(); label=QLabel("AURA desktop shell version 1.0 • Windows • Python"); label.setObjectName("Muted"); p.box.addWidget(label)
        reset=QPushButton("Restore default preferences"); reset.clicked.connect(self.reset_settings); p.box.addWidget(reset)
        l.addWidget(p); l.addStretch(); return w

    def persist_checks(self):
        self.settings["voice"]=self.voice_check.isChecked()
        self.settings["voice_gender"]="male" if self.voice_gender.currentIndex()==1 else "female"
        self.save_settings()

    def reset_settings(self):
        self.settings={"voice":True,"voice_gender":"female","confirm_live":True}; self.save_settings()
        self.voice_check.setChecked(True)
        self.voice_gender.setCurrentIndex(0)

    def start_voice(self):
        if self.process and self.process.poll() is None: return
        python=ROOT/".venv"/"Scripts"/"python.exe"
        if not python.exists(): python=Path(sys.executable)
        args=[str(python),str(ROOT/"aura_controls.py"),"--voice-only","--voice-gender",self.settings.get("voice_gender","female")]
        try:
            self.process=subprocess.Popen(args,cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            self.status.setText("AURA voice assistant is starting — microphone active")
        except OSError as exc:
            QMessageBox.critical(self,"Could not start AURA",f"AURA could not launch its voice assistant.\\n\\n{exc}")
            self.process=None
            self.status.setText("Voice launch failed")

    def start_safe(self):
        if self.process and self.process.poll() is None: return
        python=ROOT/".venv"/"Scripts"/"python.exe"
        if not python.exists(): python=Path(sys.executable)
        args=[str(python),str(ROOT/"aura_controls.py"),"--voice-gender",self.settings.get("voice_gender","female")]
        if not self.voice_check.isChecked(): args.append("--no-voice")
        try:
            self.process=subprocess.Popen(args,cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            self.status.setText("Starting safe preview…")
        except OSError as exc:
            QMessageBox.critical(self,"Could not start AURA",f"AURA could not launch its controller.\n\n{exc}")
            self.process=None
            self.status.setText("Launch failed")

    def stop_session(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try: self.process.wait(timeout=3)
            except subprocess.TimeoutExpired: self.process.kill()
        self.process=None; self.status.setText("AURA is idle")

    def refresh_status(self):
        if self.process and self.process.poll() is not None:
            code=self.process.returncode; self.process=None
            self.status.setText("Session stopped" if code == 0 else f"Session ended with an error (exit {code}). Check camera, dependencies and microphone permissions.")

    def closeEvent(self,event):
        self.stop_session(); event.accept()

if __name__=="__main__":
    app=QApplication(sys.argv); app.setFont(QFont("Segoe UI",10))
    window=AURA(); window.show(); sys.exit(app.exec())
