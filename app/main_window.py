from PySide6.QtWidgets import QMainWindow, QTabWidget, QWidget

class MainWindows(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Study Monitor")
        self.setMinimumSize(1000, 650)
        
        self.tabs = QTabWidget()
        self.monitor_tab = QTabWidget()
        self.history_tab = QWidget()
        self.settings_tab = QWidget()
        
        self.tabs.addTab(self.monitor_tab, "Monitor")
        self.tabs.addTab(self.history_tab, "History")
        self.tabs.addTab(self.settings_tab, "Settings")
        
        self.setCentralWidget(self.tabs)
        