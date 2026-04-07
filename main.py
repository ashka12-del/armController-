import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                               QVBoxLayout, QPushButton, QFrame, QLabel, QStackedWidget)
from PySide6.QtCore import Qt
from dashboard import DashboardPage
from jog_control import JogControlPage

class TitanMain(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Titan_OS - Advanced Robotic Control")
        self.resize(1300, 900)

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        self.layout = QHBoxLayout(main_widget)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        self.setup_sidebar()

        self.right_container = QVBoxLayout()
        self.right_container.setContentsMargins(0, 0, 0, 0)
        self.right_container.setSpacing(0)
        
        self.setup_header(self.right_container)

        self.pages = QStackedWidget()
        self.dash_page = DashboardPage()
        self.jog_page = JogControlPage()
        
        self.pages.addWidget(self.dash_page) # Index 0
        self.pages.addWidget(self.jog_page)  # Index 1
        
        self.jog_page.joint_changed.connect(self.dash_page.update_joint_display)

        self.right_container.addWidget(self.pages)
        self.layout.addLayout(self.right_container)
        self.apply_global_styles()

    def setup_sidebar(self):
        sidebar = QFrame(); sidebar.setObjectName("Sidebar"); sidebar.setFixedWidth(220)
        lay = QVBoxLayout(sidebar)
        logo = QLabel("ARM CONTROLLER"); logo.setStyleSheet("color: #3b82f6; font-weight: 900; padding: 25px 15px; font-size: 16px; letter-spacing: 1px;")
        lay.addWidget(logo)

        menus = [("Dashboard", 0), ("Jog Control", 1), ("Settings", 0)]
        for name, idx in menus:
            btn = QPushButton(f"  {name}"); btn.setFixedHeight(50); btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, i=idx: self.pages.setCurrentIndex(i))
            lay.addWidget(btn)
        lay.addStretch(); self.layout.addWidget(sidebar)

    def setup_header(self, layout):
        header = QFrame(); header.setObjectName("Header"); header.setFixedHeight(85)
        h_lay = QHBoxLayout(header); h_lay.setContentsMargins(25, 0, 25, 0)
        
        status_l = QHBoxLayout(); status_l.setSpacing(15)
        dot = QFrame(); dot.setFixedSize(12, 12); dot.setStyleSheet("background-color: #10b981; border-radius: 6px;")
        status_l.addWidget(dot); status_l.addWidget(QLabel("Connected"))
        status_l.addWidget(QLabel("Mode: <span style='color: white;'>Manual</span>"))
        status_l.addWidget(QLabel("Status: <span style='color: #10b981;'>Ready</span>"))
        h_lay.addLayout(status_l); h_lay.addStretch()
        
        btn_lay = QHBoxLayout(); btn_lay.setSpacing(12)
        self.btn_en = QPushButton("Enable"); self.btn_en.setObjectName("EnableBtn_Header")
        self.btn_es = QPushButton("E-Stop"); self.btn_es.setObjectName("EstopBtn_Header")
        self.btn_pwr = QPushButton("⏻"); self.btn_pwr.setObjectName("PowerBtn_Header")
        for b in [self.btn_en, self.btn_es, self.btn_pwr]:
            b.setFixedSize(85, 50); b.setCursor(Qt.PointingHandCursor); btn_lay.addWidget(b)
        h_lay.addLayout(btn_lay); layout.addWidget(header)

    def apply_global_styles(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #080a0f; }
            #Sidebar { background-color: #0c0e12; border-right: 1px solid #1e293b; }
            #Header { background-color: #0c0e12; border-bottom: 1px solid #1e293b; }
            QLabel { color: #94a3b8; font-weight: bold; font-size: 12px; }
            QPushButton { background: transparent; color: #94a3b8; text-align: left; padding-left: 20px; border: none; font-weight: bold; }
            QPushButton:hover { background-color: #1e293b; color: #3b82f6; }
            
            #EnableBtn_Header { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4ade80, stop:1 #166534); color: white; border-radius: 4px; text-align: center; padding-left: 0; }
            #EnableBtn_Header:hover { border: 1px solid white; }
            #EnableBtn_Header:pressed { padding-top: 5px; background: #166534; }

            #EstopBtn_Header { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ef4444, stop:1 #7f1d1d); color: white; border-radius: 4px; text-align: center; padding-left: 0; }
            #EstopBtn_Header:hover { border: 1px solid white; }
            #EstopBtn_Header:pressed { padding-top: 5px; background: #7f1d1d; }

            #PowerBtn_Header { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1e293b, stop:1 #080a0f); color: #ef4444; border-radius: 4px; font-size: 20px; text-align: center; padding-left: 0; }
            #PowerBtn_Header:hover { border: 1px solid #ef4444; }
            #PowerBtn_Header:pressed { padding-top: 5px; background: #000000; }
        """)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TitanMain()
    window.show()
    sys.exit(app.exec())