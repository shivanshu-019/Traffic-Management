import cv2
from collections import Counter

class VisionEngine:
    """YOLO vehicle detector. Uses COCO classes; custom classes need a separately trained model."""
    def __init__(self):
        self.model = None
        self.available = False
        self.message = "AI model not loaded yet."
        try:
            from ultralytics import YOLO
            self.model = YOLO("yolov8n.pt")  # downloads official pretrained weights on first run
            self.available = True
            self.message = "YOLOv8 nano loaded (COCO vehicle classes)."
        except Exception as exc:
            self.message = f"YOLO unavailable: {exc}. Install requirements and restart."

    def process(self, frame, signals):
        counts = Counter()
        labels = {2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}
        annotated = frame.copy()
        if self.model is not None:
            try:
                result = self.model.predict(frame, imgsz=640, conf=0.35, verbose=False)[0]
                for box in result.boxes:
                    cls = int(box.cls[0])
                    if cls not in labels:
                        continue
                    name = labels[cls]
                    counts[name] += 1
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    cv2.rectangle(annotated, (x1,y1), (x2,y2), (40,220,120), 2)
                    cv2.putText(annotated, name, (x1,max(20,y1-7)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (40,220,120), 2)
            except Exception as exc:
                self.message = f"Detection error: {exc}"
        else:
            cv2.putText(annotated, "YOLO not available - install dependencies",
                        (20,35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)
        cv2.putText(annotated, "DEMO ONLY - NOT CONNECTED TO ROAD SIGNALS",
                    (12, annotated.shape[0]-15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,255), 2)
        return annotated, dict(counts)
