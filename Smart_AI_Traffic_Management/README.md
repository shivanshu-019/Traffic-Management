# Smart AI Traffic Management — Laptop Prototype

A local B.Tech project prototype based on the uploaded synopsis. It includes:
- Flask web dashboard
- YOLOv8 nano vehicle detection (COCO: car, motorcycle, bus, truck)
- OpenCV webcam or recorded-video input
- PCU-inspired density estimate and adaptive/fixed signal simulation
- Manual emergency-priority demonstration
- SQLite traffic snapshots and CSV export

## Important scope and safety notes
This is a software-only simulation. It does not control real traffic lights or hardware.
The default pretrained COCO model does **not** identify ambulances, fire engines, or auto-rickshaws as dedicated classes. Emergency priority is manually triggered for demonstration. A custom, properly labelled and trained model is needed for those classes.
The first run downloads `yolov8n.pt` from Ultralytics and requires internet. Later runs can use the downloaded model offline.
A single camera feed is not calibrated to four approach roads. In this starter prototype, the detected total is distributed evenly across four approaches. For true lane-wise density, use four camera feeds or configure four region-of-interest zones and calibrate the camera.

## Requirements
- Windows 10/11
- Python 3.10 or 3.11 (64-bit recommended)
- 8 GB RAM minimum; 16 GB recommended
- Webcam or MP4 traffic video
- Internet for first dependency/model download

## Run on Windows
1. Install Python 3.11 from https://www.python.org/downloads/ . During setup, tick **Add Python to PATH**.
2. Extract this ZIP to a folder such as `C:\Smart_AI_Traffic_Management`.
3. Open that folder in File Explorer.
4. Double-click `run_windows.bat`. It creates `.venv`, installs dependencies and starts Flask.
5. Wait for the message `Running on http://127.0.0.1:5000`.
6. Open Chrome/Brave and visit `http://127.0.0.1:5000`.
7. Click **Start Webcam** and allow camera access if Windows asks.
8. Or place a traffic video named `traffic_sample.mp4` inside the `data` folder and click **Play Sample Video**.
9. Use Adaptive AI / Fixed Time and Emergency Priority Demo controls. Download the CSV report from the dashboard.

## Run manually in VS Code / terminal
Open the project folder in VS Code, choose Terminal > New Terminal, then run:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

If PowerShell blocks activation, use Command Prompt and run:
```bat
.venv\Scripts\activate.bat
pip install -r requirements.txt
python app.py
```

## Common issues
- `py is not recognized`: reinstall Python and enable Add Python to PATH, or use `python` instead of `py`.
- Webcam unavailable: close other camera apps, check Windows Settings > Privacy & security > Camera, then restart the app.
- `torch`/Ultralytics installation fails: install a current 64-bit Python 3.10/3.11, update pip, and retry. CPU-only inference is slower.
- Port 5000 busy: close the other local Flask app or change port 5000 in `app.py`.
- Blank detections: ensure a well-lit traffic scene is visible; YOLO weights download on first run.
- Browser dashboard charts need internet to load Chart.js from its CDN.

## Project structure
```text
Smart_AI_Traffic_Management/
├── app.py
├── controller.py
├── database.py
├── vision.py
├── requirements.txt
├── run_windows.bat
├── README.md
├── templates/index.html
├── static/style.css
├── static/app.js
├── data/                 # SQLite DB and optional traffic_sample.mp4
└── evidence/             # reserved for future violation snapshots
```

## Synopsis mapping / implementation status
| Synopsis feature | This prototype |
|---|---|
| Video acquisition and preprocessing | OpenCV webcam / MP4 input |
| YOLO vehicle detection | COCO vehicle classes |
| Tracking and lane-wise counting | Basic frame count; no persistent SORT IDs yet |
| PCU density | Approximate prototype estimate |
| Adaptive signal formula | Density-proportional timing with min/max bounds |
| Emergency priority | Manual demo trigger, not visual recognition |
| Red-light violation evidence | Manual simulated event logging; automatic crossing detection/evidence capture remains future work |
| Dashboard and database | Flask, Chart.js, SQLite, CSV |
| Fixed-time fallback | Fixed mode available; no automatic hardware failover |

This is a functional starter prototype, not a validated traffic-control product. Extend and test each module before presenting performance claims.
