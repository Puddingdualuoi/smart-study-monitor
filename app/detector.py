from ultralytics import YOLO

class Detector:
    def __init__(self, model_path):
        self.model = YOLO(model_path)
    def detect(self, frame, conf=0.5):
        result = self.model(frame, conf=conf, verbose=False)[0]
        detections = []
        for box in result.boxes:
            class_id = int(box.cls[0])
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            detections.append({
                "cls":result.names[class_id],
                "conf": float(box.conf[0]),
                "box":(int(x1), int(y1), int(x2), int(y2))
            })
        return detections
    