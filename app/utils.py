import cv2
import numpy as np
from PySide6.QtGui import QImage

def read_image(path):
    try:
        data = np.fromfile(path,dtype=np.uint8)
        return cv2.imdecode(data, cv2.IMREAD_COLOR)
    except (OSError, cv2.error):
        return None
def bgr_to_qimage(frame):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    height, width, channels = rgb.shape
    bytes_per_line = channels*width
    image = QImage(rgb.data, width, height, bytes_per_line, QImage.Format_RGB888)
    return image.copy()

COLORS = [ (255,0,0), (0,255,0), (0,0,255)
          ,(255,255,0), (0,255,255), (255,0,255)
          ,(0,165,255),(150,0,200)]
def class_color(name):
    total=0
    for c in name:
        total = total + ord(c)
    index = total % len(COLORS)
    return COLORS[index]

def draw_detections(frame, detections):
    out = frame.copy()
    for det in detections:
        x1, y1, x2, y2 = det["box"]
        color = class_color(det["cls"])
        cv2.rectangle(out, (x1,y1), (x2, y2), color, 2)
        label = f'{det["cls"]} {det["conf"]:.2f}'
        (tw, th), _=cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(out, (x1, y1-th-6), (x1+tw, y1), color, -1)
        cv2.putText(out, label, (x1, y1-4), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255),2)
    return out

