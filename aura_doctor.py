"""AURA system check: verify Python dependencies, offline voice model and optional devices."""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUIRED = {
    "cv2": "opencv-python",
    "mediapipe": "mediapipe",
    "pyautogui": "pyautogui",
    "vosk": "vosk",
    "sounddevice": "sounddevice",
    "dotenv": "python-dotenv",
}

def model_files_present(root: Path = ROOT) -> bool:
    model = root / "vosk-model-small-en-in-0.4"
    required = (
        model / "am" / "final.mdl",
        model / "conf" / "model.conf",
        model / "graph" / "HCLG.fst",
    )
    return all(path.is_file() for path in required)

def report(ok: bool | None, label: str, detail: str) -> None:
    tag = "PASS" if ok is True else "WARN" if ok is None else "FAIL"
    print(f"[{tag}] {label}: {detail}")

def main() -> int:
    parser = argparse.ArgumentParser(description="Check whether AURA is ready to run.")
    parser.add_argument("--camera", action="store_true", help="also test the default webcam")
    args = parser.parse_args()

    version = sys.version_info
    supported = version >= (3, 10) and version < (3, 13)
    report(supported, "Python", f"{version.major}.{version.minor}.{version.micro} (supported: 3.10–3.12)")
    failures = 0
    for module, package in REQUIRED.items():
        present = importlib.util.find_spec(module) is not None
        report(present, package, "installed" if present else "not installed")
        failures += not present

    model_ok = model_files_present()
    report(model_ok, "Offline voice model", str(ROOT / "vosk-model-small-en-in-0.4") if model_ok else "model files are incomplete")
    failures += not model_ok

    if importlib.util.find_spec("sounddevice"):
        try:
            import sounddevice as sd
            inputs = [d for d in sd.query_devices() if d.get("max_input_channels", 0) > 0]
            report(bool(inputs), "Microphone", f"{len(inputs)} input device(s) found" if inputs else "no input device detected")
        except Exception as exc:
            report(None, "Microphone", f"could not query devices ({type(exc).__name__})")

    if args.camera and importlib.util.find_spec("cv2"):
        try:
            import cv2
            camera = cv2.VideoCapture(0)
            camera_ok = camera.isOpened()
            if camera_ok:
                camera_ok, _ = camera.read()
            camera.release()
            report(camera_ok, "Webcam", "camera 0 opened and returned a frame" if camera_ok else "camera 0 unavailable; close other camera apps or try --camera 1 in AURA")
            failures += not camera_ok
        except Exception as exc:
            report(False, "Webcam", f"{type(exc).__name__}: {exc}")
            failures += 1

    if not supported:
        failures += 1
    if failures:
        print(f"\nAURA is not ready: {failures} required check(s) failed.")
        print("Run .\\setup.ps1, then run python aura_doctor.py again.")
        return 1
    print("\nAURA environment checks passed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
