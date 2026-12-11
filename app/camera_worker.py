import cv2
from PySide6.QtCore import QThread, Signal
from app.utils import draw_detections

class CameraWorker(QThread):
    frame_ready = Signal(object, list)
    camera_failed = Signal(str)
    
    def __init__(self, detector, camera_index =0, conf= 0.5):
        super().__init__()
        self.detector = detector
        self.camera_index= camera_index
        self.conf= conf
        self.running = False
        
    def run(self):
        self.running = True
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            self.camera_failed.emit(f"Camera {self.camera_index} not found. Check Settings.")
            return
        while self.running:
            ok, frame = cap.read()
            if not ok:
                break
            detections = self.detector.detect(frame, conf= self.conf)
            drawn = draw_detections(frame, detections)
            self.frame_ready.emit(drawn, detections)
            
        cap.release()
    
    def stop(self):
        self.running = False
        self.wait()
        
                         