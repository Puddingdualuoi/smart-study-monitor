from datetime import datetime
from pathlib import Path
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QPixmap
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtWidgets import (QFileDialog, QHBoxLayout, QLabel,QListWidget, QMainWindow, QMessageBox, QPushButton,QSizePolicy,QSlider ,QTabWidget, QVBoxLayout, QWidget, QAbstractItemView, QHeaderView, QTableWidget,  QTableWidgetItem , QCheckBox, QFormLayout, QLineEdit, QSpinBox)
from app.detector import Detector
from app.camera_worker import CameraWorker
from app.utils import bgr_to_qimage, draw_detections, format_duration ,read_image
from app.database import Database
from app.settings import load_settings, save_settings
STATUS_COLORS = {
    "FOCUSED": ("#2e7d32", "white"),
    "PHONE SEEN": ("#f9a825", "black"),
    "ALERT": ("#c62828", "white"),
    "NO PERSON": ("#757575", "white"),
    "CAMERA OFF": ("#e0e0e0", "#424242"),
}

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Study Monitor")
        self.setMinimumSize(1000, 650)
        self.original_image = None
        self.current_pixmap = None
        self.settings = load_settings()
        try:
            self.detector = Detector(self.settings["model_path"])
        except Exception:
            self.detector = None
            self.show_model_error()
        self.detections=[]
        self.worker = None
        self.last_state = None
        self.db = Database()
        self.session_start = None
        self.alert_sound = QSoundEffect()
        sound_path = Path(__file__).parent.parent / "assets" / "alert.wav"
        self.alert_sound.setSource(QUrl.fromLocalFile(str(sound_path)))
        self.alert_sound.setLoopCount(QSoundEffect.Loop.Infinite.value)
        self.tabs = QTabWidget()
        self.monitor_tab = QWidget()
        self.history_tab = QWidget()
        self.settings_tab = QWidget()
        
        self.tabs.addTab(self.monitor_tab, "Monitor")
        self.tabs.addTab(self.history_tab, "History")
        self.tabs.addTab(self.settings_tab, "Settings")
        
        self.setCentralWidget(self.tabs)
        self.build_monitor_tab()
        self.build_history_tab()
        self.load_history()
        self.build_settings_tab()

    def build_monitor_tab(self):
        self.image_label = QLabel("Open an image to start")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.image_label.setStyleSheet("background-color: #eeeeee; color: #424242;")
        
        self.open_button = QPushButton("Open image")
        self.open_button.clicked.connect(self.open_image)
        self.start_button = QPushButton("Start camera")
        self.start_button.clicked.connect(self.start_camera)
        self.stop_button = QPushButton("Stop")
        self.stop_button.clicked.connect(self.stop_camera)
        self.stop_button.setEnabled(False)
        
        
        self.conf_label = QLabel("Confidence: 0.50")
        self.conf_slider = QSlider(Qt.Horizontal)
        self.conf_slider.setRange(10,90)
        self.conf_slider.setValue(50)
        self.conf_slider.setFixedWidth(240)
        self.conf_slider.valueChanged.connect(self.on_conf_changed)
        
        
        
        button_row = QHBoxLayout()
        button_row.addWidget(self.open_button)
        button_row.addWidget(self.start_button)
        button_row.addWidget(self.stop_button)
        button_row.addStretch()
        button_row.addWidget(self.conf_label)
        button_row.addWidget(self.conf_slider)
        
        left_column = QVBoxLayout()
        left_column.addWidget(self.image_label, stretch=1)
        left_column.addLayout(button_row)
        
        main_layout = QHBoxLayout(self.monitor_tab)
        main_layout.setContentsMargins(16,16,16,16)
        main_layout.setSpacing(16)
        main_layout.addLayout(left_column, stretch=1)
        self.object_list = QListWidget()
        
        right_panel= QWidget()
        right_panel.setFixedWidth(280)
        right_column = QVBoxLayout(right_panel)
        right_column.setContentsMargins(0,0,0,0)
        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFixedHeight(48)
        right_column.addWidget(self.status_label)
        self.set_status("CAMERA OFF")
        
        self.fps_label = QLabel("FPS: --")
        right_column.addWidget(self.fps_label)
        
        self.stats_label = QLabel()
        right_column.addWidget(self.stats_label)
        self.show_session_stats({"total_sec": 0, "focused_sec": 0, "phone_sec": 0, "alerts": 0})
        
        
        right_column.addWidget(QLabel("Detected objects"))
        right_column.addWidget(self.object_list)
        
        main_layout.addWidget(right_panel)
        
    def build_history_tab(self):
        self.history_table = QTableWidget(0, 6)
        self.history_table.setHorizontalHeaderLabels(["Date", "Start time", "Duration", "Focused %", "Phone time", "Alerts"])
        self.history_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.history_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.history_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.load_history)
        self.delete_button = QPushButton("Delete")
        self.delete_button.clicked.connect(self.delete_selected)

        button_row = QHBoxLayout()
        button_row.addWidget(self.refresh_button)
        button_row.addWidget(self.delete_button)
        button_row.addStretch()

        layout = QVBoxLayout(self.history_tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        layout.addWidget(self.history_table)
        layout.addLayout(button_row)


    def open_image(self):
        path, _= QFileDialog.getOpenFileName(self, "Open image", "", "Images (*.jpg *.jpeg *.png)")
        if not path:
            return
        image = read_image(path)
        if image is None:
            QMessageBox.warning(self,"Cannot open file","This file is not a valid image.")
            return
        self.original_image=image
        self.run_detection()
        
    def on_conf_changed(self, value):
        self.conf_label.setText(f"Confidence: {value / 100:.2f}")
        if self.worker is not None:
            self.worker.conf = value /100
        else:
            self.run_detection()
            
        
        
    def run_detection(self):
        if self.original_image is None:
            return
        if self.detector is None:
            self.show_image(self.original_image)
            return
        self.detections = self.detector.detect(self.original_image,conf= self.conf_slider.value()/100)
        drawn = draw_detections(self.original_image, self.detections)
        self.show_image(drawn)
        self.update_object_list(self.detections)
    def show_image(self, image):
        self.current_pixmap=QPixmap.fromImage(bgr_to_qimage(image))
        self.update_image_label()
    def update_image_label(self):
        if self.current_pixmap is None:
            return
        scaled = self.current_pixmap.scaled(self.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.image_label.setPixmap(scaled)
        
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_image_label()
        
    def update_object_list(self, detections):
        self.object_list.clear()
        for det in detections:
            self.object_list.addItem(f'{det["cls"]} {det["conf"]:.2f}')

    def set_running(self, running):
        self.start_button.setEnabled(not running)
        self.open_button.setEnabled(not running)
        self.stop_button.setEnabled(running)

    def start_camera(self):
        if self.detector is None:
            self.show_model_error()
            return
        self.session_start = datetime.now().isoformat(timespec="seconds")
        self.worker = CameraWorker(self.detector, self.settings["camera_index"], self.conf_slider.value() / 100, self.settings["alert_delay"])
        self.worker.frame_ready.connect(self.on_frame_ready)
        self.worker.camera_failed.connect(self.on_camera_failed)
        self.worker.start()
        self.set_running(True)

    def stop_camera(self):
        if self.worker is not None:
            self.worker.stop()
            t = self.worker.tracker
            if t.total_sec > 0:
                ended = datetime.now().isoformat(timespec="seconds")
                self.db.save_session(self.session_start, ended, t.total_sec, t.focused_sec, t.phone_sec, t.alerts)
                self.load_history()
            self.worker = None
        self.set_running(False)
        self.fps_label.setText("FPS: --")
        self.set_status("CAMERA OFF")
        self.last_state = None
        self.alert_sound.stop()

    def on_frame_ready(self, image, detections,stats):
        if self.worker is None:
            return
        self.detections = detections
        self.show_image(image)
        self.update_object_list(detections)  
        self.fps_label.setText(f"FPS: {stats['fps']:.1f}")
        state = stats["state"]
        if state == "ALERT" and self.last_state != "ALERT" and self.settings["sound_on"]:
            self.alert_sound.play()
        elif state != "ALERT" and self.last_state == "ALERT":
            self.alert_sound.stop()
        self.last_state = state
        self.set_status(state)
        self.show_session_stats(stats)
        
        
    
    def on_camera_failed(self, message):
        self.stop_camera()
        QMessageBox.warning(self, "Camera error", message)
        
    def closeEvent(self, event):
        self.stop_camera()
        super().closeEvent(event)
        
    def set_status(self, state):
        bg , fg = STATUS_COLORS[state]
        self.status_label.setText(state)
        self.status_label.setStyleSheet(f"background-color: {bg}; color: {fg}; border-radius: 8px;" " font-size: 16px; font-weight: bold;")
        
    def show_session_stats(self, stats):
        self.stats_label.setText(
            f"Total time: {format_duration(stats['total_sec'])}\n"
            f"Focused: {format_duration(stats['focused_sec'])}\n"
            f"Phone: {format_duration(stats['phone_sec'])}\n"
            f"Alerts: {stats['alerts']}"
        )
    def load_history(self):
        sessions = self.db.get_sessions()
        self.session_ids = [session[0] for session in sessions]
        
        self.history_table.setRowCount(len(sessions))
        for row, session in enumerate(sessions):
            session_id, started_at, ended_at, total_sec, focused_sec, phone_sec, alerts = session
            date, start_time = started_at.split("T")
            if total_sec > 0:
                percent = focused_sec / total_sec * 100
            else:
                percent = 0
            values = [date, start_time, format_duration(total_sec), f"{percent:.0f}%", format_duration(phone_sec), str(alerts)]
            for col, value in enumerate(values):
                self.history_table.setItem(row, col, QTableWidgetItem(value))
        self.history_table.clearSelection()

    def delete_selected(self):
        selected = self.history_table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Delete session", "Please select a session first.")
            return
        answer = QMessageBox.question(self, "Delete session", "Delete this session? This cannot be undone.")
        if answer != QMessageBox.Yes:
            return
        row = selected[0].row()
        self.db.delete_session(self.session_ids[row])
        self.load_history()

    def build_settings_tab(self):
        self.delay_input = QSpinBox()
        self.delay_input.setRange(1, 300)
        self.delay_input.setValue(self.settings["alert_delay"])
        self.camera_input = QSpinBox()
        self.camera_input.setRange(0, 9)
        self.camera_input.setValue(self.settings["camera_index"])
        self.model_input = QLineEdit(self.settings["model_path"])
        self.sound_input = QCheckBox("Play sound on alert")
        self.sound_input.setChecked(self.settings["sound_on"])
        self.save_button = QPushButton("Save")
        self.save_button.clicked.connect(self.on_save_settings)

        form = QFormLayout(self.settings_tab)
        form.setContentsMargins(16, 16, 16, 16)
        form.setSpacing(16)
        form.addRow("Alert delay (seconds)", self.delay_input)
        form.addRow("Camera index", self.camera_input)
        form.addRow("Model file", self.model_input)
        form.addRow("Sound", self.sound_input)
        form.addRow(self.save_button)

    def on_save_settings(self):
        self.settings["alert_delay"] = self.delay_input.value()
        self.settings["camera_index"] = self.camera_input.value()
        self.settings["model_path"] = self.model_input.text().strip() or "yolo11n.pt"
        self.settings["sound_on"] = self.sound_input.isChecked()
        save_settings(self.settings)
        QMessageBox.information(self, "Settings", "Settings saved.")

    def show_model_error(self):
        name = self.settings["model_path"]
        QMessageBox.warning(self, "Model error", f"Cannot load model file '{name}'. Check Settings, then restart the app.")