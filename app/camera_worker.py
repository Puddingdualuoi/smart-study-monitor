import time
import cv2
from PySide6.QtCore import QThread, Signal
from app.utils import draw_detections
from app.focus_tracker import FocusTracker


class CameraWorker(QThread):
    frame_ready = Signal(object, list, dict)
    camera_failed = Signal(str)
    
    def __init__(self, detector, camera_index =0, conf= 0.5, alert_delay =10):
        super().__init__()
        self.detector = detector
        self.camera_index= camera_index
        self.conf= conf
        self.running = False
        self.tracker = FocusTracker(alert_delay)
        
        
    def run(self):
        self.running = True
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            self.camera_failed.emit(f"Camera {self.camera_index} not found. Check Settings.")
            return
        frame_count =0
        last_time = time.time()
        fps = 0.0
        while self.running:
            ok, frame = cap.read()
            if not ok:
                self.camera_failed.emit("Camera stopped sending images. Check the cable.")
                break
            detections = self.detector.detect(frame, conf= self.conf)
            drawn = draw_detections(frame, detections)
            frame_count +=1
            now = time.time()
            if now - last_time >=1:
                fps = frame_count / (now-last_time)
                frame_count = 0
                last_time = now
            state = self.tracker.update(detections, now)
            stats = {
                "fps": fps,
                "state": state,
                "total_sec": self.tracker.total_sec,
                "focused_sec": self.tracker.focused_sec,
                "phone_sec": self.tracker.phone_sec,
                "alerts": self.tracker.alerts,
            }
            self.frame_ready.emit(drawn, detections, stats)
            
            
        cap.release()
    
    def stop(self):
        self.running = False
        self.wait()
        
                         