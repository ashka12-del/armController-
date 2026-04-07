from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QGridLayout, QSlider
from PySide6.QtCore import Qt, Signal

class JogControlPage(QWidget):
    joint_changed = Signal(str, float)

    def __init__(self):
        super().__init__()
        self.joints = {"J1": 45.2, "J2": 30.5, "J3": 15.0, "J4": -90.0, "J5": 0.0, "J6": 12.5}
        self.joint_labels = {}
        self.step_size = 1.0
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20); layout.setSpacing(25)

        
        speed_panel = QFrame(); speed_panel.setObjectName("Panel"); speed_panel.setFixedHeight(90)
        s_lay = QVBoxLayout(speed_panel)
        hdr = QHBoxLayout(); hdr.addWidget(QLabel("MOVEMENT SPEED"))
        self.sp_val_lbl = QLabel("33%"); self.sp_val_lbl.setStyleSheet("color: #3b82f6; font-weight: bold;")
        hdr.addStretch(); hdr.addWidget(self.sp_val_lbl); s_lay.addLayout(hdr)
        
        self.slider = QSlider(Qt.Horizontal); self.slider.setRange(1, 100); self.slider.setValue(33)
        self.slider.valueChanged.connect(self.update_sp); s_lay.addWidget(self.slider); layout.addWidget(speed_panel)

        
        container = QHBoxLayout(); container.setSpacing(40)
        
       
        axis_v = QVBoxLayout(); axis_v.addWidget(QLabel("MANUAL AXIS STEP"))
        grid_a = QGridLayout(); grid_a.setSpacing(10)
        
        for i, (name, val) in enumerate(self.joints.items()):
            
            row_frame = QFrame(); row_frame.setObjectName("Panel"); row_frame.setFixedWidth(350)
            row_lay = QHBoxLayout(row_frame); row_lay.setContentsMargins(15, 5, 15, 5)
            
            name_lbl = QLabel(name); name_lbl.setFixedWidth(30)
            
           
            btn_m = QPushButton("<"); btn_m.setObjectName("StepBtn"); btn_m.setFixedSize(45, 40)
            btn_m.clicked.connect(lambda chk=False, n=name: self.move(n, -1))
            
           
            val_box = QFrame(); val_box.setObjectName("ValueBox")
            val_lay = QVBoxLayout(val_box); val_lay.setContentsMargins(0,0,0,0)
            l_v = QLabel(f"{val}°"); l_v.setAlignment(Qt.AlignCenter)
            l_v.setStyleSheet("color: #3b82f6; font-weight: 900; font-size: 14px;")
            self.joint_labels[name] = l_v
            val_lay.addWidget(l_v)
            
           
            btn_p = QPushButton(">"); btn_p.setObjectName("StepBtn"); btn_p.setFixedSize(45, 40)
            btn_p.clicked.connect(lambda chk=False, n=name: self.move(n, 1))
            
            row_lay.addWidget(name_lbl)
            row_lay.addStretch()
            row_lay.addWidget(btn_m)
            row_lay.addWidget(val_box, 1) # Value box takes available space
            row_lay.addWidget(btn_p)
            
            grid_a.addWidget(row_frame, i, 0)
        axis_v.addLayout(grid_a); axis_v.addStretch(); container.addLayout(axis_v)

       
        lin_v = QVBoxLayout(); lin_v.addWidget(QLabel("LINEAR STEP FEED"))
        grid_l = QGridLayout(); grid_l.setSpacing(12)
        
        for i, axis in enumerate(["X", "Y", "Z", "RX", "RY", "RZ"]):
            p = QFrame(); p.setObjectName("Panel"); p.setFixedSize(220, 100)
            p_lay = QVBoxLayout(p)
            p_lay.addWidget(QLabel(f"{axis} MOVEMENT"), 0, Qt.AlignCenter)
            
            btn_lay = QHBoxLayout(); btn_lay.setSpacing(5)
            bm = QPushButton("—"); bp = QPushButton("+")
            for b in [bm, bp]: 
                b.setObjectName("StepBtn"); b.setFixedHeight(40); btn_lay.addWidget(b)
            p_lay.addLayout(btn_lay)
            grid_l.addWidget(p, i // 2, i % 2)
            
        lin_v.addLayout(grid_l); lin_v.addStretch(); container.addLayout(lin_v)
        
        layout.addLayout(container); layout.addStretch(); self.apply_styles()

    def update_sp(self, v): 
        self.sp_val_lbl.setText(f"{v}%")
        self.step_size = v / 33.0

    def move(self, n, d):
        self.joints[n] = round(self.joints[n] + (d * self.step_size), 1)
        self.joint_labels[n].setText(f"{self.joints[n]}°")
        self.joint_changed.emit(n, self.joints[n])

    def apply_styles(self):
        self.setStyleSheet("""
            #Panel { 
                background-color: #0d1117; 
                border: 1px solid #1e293b; 
                border-radius: 6px; 
            }
            #ValueBox {
                background-color: #080a0f;
                border: 1px solid #334155;
                border-radius: 4px;
                min-width: 80px;
                margin: 0px 10px;
            }
            #StepBtn { 
                background-color: #1e293b; 
                color: white; 
                border: 1px solid #334155; 
                font-size: 16px; 
                font-weight: bold; 
                border-radius: 4px; 
            }
            #StepBtn:hover { 
                background-color: #2d3d5a; 
                border-color: #3b82f6; 
                color: #3b82f6;
            }
            #StepBtn:pressed { 
                background-color: #0f172a; 
                padding-top: 4px; 
            }
            QLabel { color: #94a3b8; font-weight: bold; font-size: 11px; }
        """)