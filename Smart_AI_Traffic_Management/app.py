from flask import Flask, render_template, jsonify, request, Response, send_file
from controller import TrafficController
from database import init_db, save_snapshot, save_event, get_summary, get_events, export_csv
from vision import VisionEngine
import threading, time, cv2, os

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-for-local-use"
init_db()
controller = TrafficController()
vision = VisionEngine()
camera_lock = threading.Lock()
camera = None
video_path = None
latest_frame = None
latest_stats = {"north": 0, "south": 0, "east": 0, "west": 0}
running = False
processing_thread = None

def video_loop():
    global camera, latest_frame, latest_stats, running
    while running:
        with camera_lock:
            cap = camera
        if cap is None:
            time.sleep(0.2)
            continue
        ok, frame = cap.read()
        if not ok:
            # Recorded video: restart at beginning. Webcam: stop gracefully.
            if video_path and cap:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            stop_video()
            break
        annotated, counts = vision.process(frame, controller.current_states())
        latest_stats = counts
        with camera_lock:
            latest_frame = annotated
        controller.update_densities(counts)
        save_snapshot(counts, controller.get_status())
        time.sleep(0.02)

def stop_video():
    global camera, running
    running = False
    with camera_lock:
        if camera is not None:
            camera.release()
            camera = None

def mjpeg_stream():
    while True:
        with camera_lock:
            frame = None if latest_frame is None else latest_frame.copy()
        if frame is None:
            time.sleep(0.1)
            continue
        ok, buffer = cv2.imencode(".jpg", frame)
        if ok:
            yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n")
        time.sleep(0.05)

@app.route("/")
def index():
    return render_template("index.html")

@app.get("/api/status")
def api_status():
    return jsonify({"controller": controller.get_status(), "counts": latest_stats,
                    "summary": get_summary(), "video_running": running,
                    "ai_available": vision.available, "ai_message": vision.message})

@app.get("/video_feed")
def video_feed():
    return Response(mjpeg_stream(), mimetype="multipart/x-mixed-replace; boundary=frame")

@app.post("/api/mode")
def set_mode():
    mode = request.json.get("mode", "adaptive")
    if mode not in ("adaptive", "fixed"):
        return jsonify({"error": "Invalid mode"}), 400
    controller.set_mode(mode)
    return jsonify(controller.get_status())

@app.post("/api/emergency")
def emergency():
    approach = request.json.get("approach", "north")
    controller.request_emergency(approach)
    save_event("EMERGENCY PRIORITY (MANUAL DEMO)", f"Priority requested for {approach.upper()} approach")
    return jsonify(controller.get_status())

@app.post("/api/video/start")
def start_video():
    global camera, video_path, running, processing_thread
    source = request.json.get("source", "webcam")
    stop_video()
    time.sleep(0.15)
    if source == "webcam":
        cap = cv2.VideoCapture(0)
        video_path = None
    elif source == "sample":
        sample = os.path.join("data", "traffic_sample.mp4")
        if not os.path.exists(sample):
            return jsonify({"error": "Add a traffic video named data/traffic_sample.mp4 first."}), 400
        cap = cv2.VideoCapture(sample)
        video_path = sample
    else:
        return jsonify({"error": "Unknown video source"}), 400
    if not cap.isOpened():
        cap.release()
        return jsonify({"error": "Could not open video source. Check webcam permissions or video file."}), 400
    with camera_lock:
        camera = cap
    running = True
    processing_thread = threading.Thread(target=video_loop, daemon=True)
    processing_thread.start()
    return jsonify({"message": "Video processing started"})

@app.post("/api/video/stop")
def video_stop():
    stop_video()
    return jsonify({"message": "Video stopped"})

@app.post("/api/violation-demo")
def violation_demo():
    approach = request.json.get("approach", "north")
    if approach not in ("north", "east", "south", "west"):
        return jsonify({"error": "Invalid approach"}), 400
    details = f"Simulated red-light crossing event on {approach.upper()} approach. This is a manual demonstration, not automatic enforcement."
    save_event("RED-LIGHT VIOLATION (SIMULATED)", details)
    return jsonify({"message": "Demo violation event recorded"})

@app.post("/api/reset")
def reset():
    controller.reset()
    return jsonify(controller.get_status())

@app.get("/api/events")
def events():
    return jsonify(get_events())

@app.get("/reports/traffic.csv")
def report():
    path = export_csv()
    return send_file(path, as_attachment=True, download_name="traffic_report.csv")

if __name__ == "__main__":
    print("Open http://127.0.0.1:5000 in your browser")
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True)
