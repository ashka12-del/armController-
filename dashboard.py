import sys
import json
import datetime
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QGridLayout, QFrame, QPushButton, QScrollArea, 
                               QLineEdit, QFileDialog, QInputDialog, QDialog)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.presets_data = [] 
        self.joint_labels_dict = {} 
        self.telemetry_labels_dict = {} 
        self.log_entries = [] # সব লগ স্টোর করার জন্য
        
        self.main_h_layout = QHBoxLayout(self)
        self.main_h_layout.setContentsMargins(15, 15, 15, 15)
        self.main_h_layout.setSpacing(20)

        # --- LEFT SIDE ---
        left_container = QWidget()
        left_layout = QVBoxLayout(left_container)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(15)

        left_layout.addWidget(QLabel("SA2.41 EBAT OVERVIEW"))
        self.setup_status_cards(left_layout)
        self.setup_action_buttons(left_layout)

        mid_row = QHBoxLayout(); mid_row.setSpacing(20)
        self.telemetry_panel = self.create_full_telemetry_panel()
        mid_row.addWidget(self.telemetry_panel, 3)

        self.preset_panel = self.create_preset_bank_panel()
        mid_row.addWidget(self.preset_panel, 2)
        left_layout.addLayout(mid_row)

        # --- EVENT REGISTRY / LOG SECTION (New Logic) ---
        self.log_section = self.create_log_section()
        left_layout.addWidget(self.log_section)
        
        left_layout.addStretch() 

        # --- RIGHT SIDEBAR ---
        self.setup_right_sidebar()
        self.main_h_layout.addWidget(left_container, 3)
        self.main_h_layout.addWidget(self.right_container, 1)
        self.apply_vibrant_styles()
        
        # Initial Log
        self.add_log("System Initialized", "INFO", "CORE")

    def create_log_section(self):
        p = QFrame(); p.setObjectName("HighlightPanel"); p.setFixedHeight(220)
        lay = QVBoxLayout(p)
        
        # Log Header with Filters
        head = QHBoxLayout()
        head.addWidget(QLabel("● EVENT_REGISTRY:"))
        head.addStretch()
        
        self.filter_grp = QHBoxLayout(); self.filter_grp.setSpacing(5)
        for f_name in ["ALL", "INFO", "SUCCESS", "WARN", "ERROR"]:
            btn = QPushButton(f_name); btn.setObjectName("LogFilterBtn")
            btn.setFixedSize(60, 22)
            btn.clicked.connect(lambda chk=False, n=f_name: self.filter_logs(n))
            self.filter_grp.addWidget(btn)
        head.addLayout(self.filter_grp)
        lay.addLayout(head)

        # Log Display Area
        self.log_scroll = QScrollArea()
        self.log_scroll.setWidgetResizable(True)
        self.log_scroll.setStyleSheet("background: #080a0f; border: 1px solid #1e293b; border-radius: 4px;")
        
        self.log_container = QWidget()
        self.log_lay = QVBoxLayout(self.log_container)
        self.log_lay.setContentsMargins(10, 10, 10, 10)
        self.log_lay.setSpacing(4)
        self.log_lay.setAlignment(Qt.AlignTop)
        
        self.log_scroll.setWidget(self.log_container)
        lay.addWidget(self.log_scroll)
        return p

    def add_log(self, message, type="INFO", source="UI"):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        color_map = {"INFO": "#3b82f6", "SUCCESS": "#10b981", "WARN": "#f97316", "ERROR": "#ef4444"}
        color = color_map.get(type, "white")

        log_item = QFrame(); log_item.setObjectName("LogEntry")
        l_lay = QHBoxLayout(log_item); l_lay.setContentsMargins(5, 2, 5, 2)
        
        time_lbl = QLabel(f"[{timestamp}]"); time_lbl.setStyleSheet("color: #475569;")
        type_lbl = QLabel(type); type_lbl.setStyleSheet(f"color: {color}; font-weight: bold;")
        src_lbl = QLabel(f"[{source}]"); src_lbl.setStyleSheet("color: #94a3b8;")
        msg_lbl = QLabel(message); msg_lbl.setStyleSheet("color: white;")
        
        l_lay.addWidget(time_lbl); l_lay.addWidget(type_lbl); l_lay.addWidget(src_lbl); l_lay.addWidget(msg_lbl); l_lay.addStretch()
        
        self.log_entries.append({"widget": log_item, "type": type})
        self.log_lay.insertWidget(0, log_item) # নতুন লগ উপরে দেখাবে

    def filter_logs(self, filter_type):
        for entry in self.log_entries:
            if filter_type == "ALL" or entry["type"] == filter_type:
                entry["widget"].show()
            else:
                entry["widget"].hide()

    def setup_status_cards(self, lay):
        grid = QGridLayout(); grid.setSpacing(10)
        cards = [("JOINT STATUS", "OK", "#10b981"), ("DRIVER STATUS", "OK", "#10b981"),
                 ("IO STATUS", "4 IN / 2 OUT", "#3b82f6"), ("LAST FAULT", "NONE", "#ef4444")]
        for i, (lab, val, col) in enumerate(cards):
            card = QFrame(); card.setObjectName("HighlightPanel"); card.setFixedHeight(75)
            v = QVBoxLayout(card); v.addWidget(QLabel(lab))
            l = QLabel(val); l.setStyleSheet(f"color: {col}; font-size: 13px; font-weight: bold;"); v.addWidget(l)
            grid.addWidget(card, 0, i)
        lay.addLayout(grid)

    def setup_action_buttons(self, lay):
        h = QHBoxLayout(); h.setSpacing(15)
        self.btn_home = QPushButton("HOME ALL")
        self.btn_safe = QPushButton("GO TO SAFE POSITION")
        self.btn_gripper = QPushButton("OPEN GRIPPER")
        
        # Actions for log
        self.btn_home.clicked.connect(lambda: self.add_log("Homing sequence initiated", "INFO", "SYS"))
        self.btn_safe.clicked.connect(lambda: self.add_log("Moving to safe coordinates", "SUCCESS", "CORE"))
        self.btn_gripper.clicked.connect(lambda: self.add_log("Gripper state toggled", "WARN", "UI"))

        for name, btn in [("HomeBtn_Dash", self.btn_home), ("SafeBtn_Dash", self.btn_safe), ("GripBtn_Dash", self.btn_gripper)]:
            btn.setObjectName(name); btn.setCursor(Qt.PointingHandCursor); btn.setFixedHeight(55)
            h.addWidget(btn)
        lay.addLayout(h)

    def create_full_telemetry_panel(self):
        p = QFrame(); p.setObjectName("HighlightPanel"); lay = QVBoxLayout(p)
        hdr = QLabel("ARM TELEMETRY (LIVE)"); hdr.setStyleSheet("color: #3b82f6; font-weight: 900;"); lay.addWidget(hdr)
        grid = QGridLayout(); grid.setSpacing(8)
        data_points = [("X", "343.90"), ("Y", "113.60"), ("Z", "450.00"), ("RX", "0.00"), ("RY", "-90.00"), ("RZ", "0.00"),
                       ("J1", "45.2°"), ("J2", "30.5°"), ("J3", "15.0°"), ("J4", "-90.0°"), ("J5", "0.0°"), ("J6", "12.5°")]
        for i, (name, val) in enumerate(data_points):
            box = QFrame(); box.setObjectName("HighlightPanel")
            b_lay = QVBoxLayout(box); b_lay.addWidget(QLabel(name), 0, Qt.AlignCenter)
            v = QLabel(val); col = "#3b82f6" if i < 6 else "#10b981"
            v.setStyleSheet(f"color: {col}; font-size: 12px; font-weight: bold;")
            self.telemetry_labels_dict[name] = v
            b_lay.addWidget(v, 0, Qt.AlignCenter); grid.addWidget(box, i // 4, i % 4)
        lay.addLayout(grid); lay.addStretch(); return p

    def create_preset_bank_panel(self):
        panel = QFrame(); panel.setObjectName("HighlightPanel"); lay = QVBoxLayout(panel)
        h_lay = QHBoxLayout(); h_lay.addWidget(QLabel("PRESET BANK")); h_lay.addStretch()
        for txt, func in [("+ SAVE", self.save_preset_dialog), ("IMPORT", self.import_json), ("↓ DOWNLOAD", self.export_json)]:
            btn = QPushButton(txt); btn.setObjectName("PresetActionBtn"); btn.setFixedSize(85, 24)
            btn.clicked.connect(func); h_lay.addWidget(btn)
        lay.addLayout(h_lay)
        self.search_bar = QLineEdit(); self.search_bar.setPlaceholderText("Search presets..."); self.search_bar.setObjectName("SearchBar")
        self.search_bar.textChanged.connect(self.refresh_preset_list); lay.addWidget(self.search_bar)
        self.scroll = QScrollArea(); self.scroll.setWidgetResizable(True); self.scroll.setStyleSheet("background:transparent; border:none;")
        self.scroll_content = QWidget(); self.list_lay = QVBoxLayout(self.scroll_content); self.list_lay.setAlignment(Qt.AlignTop); self.scroll.setWidget(self.scroll_content)
        lay.addWidget(self.scroll); return panel

    def setup_right_sidebar(self):
        self.right_container = QFrame(); self.right_container.setFixedWidth(320)
        self.right_container.setStyleSheet("background:#0c0e12; border-left:1px solid #1e293b;")
        right_lay = QVBoxLayout(self.right_container); right_lay.setContentsMargins(15, 15, 15, 15); right_lay.setSpacing(15)
        right_lay.addWidget(QLabel("ROBOTIC ARM - 6-DOF"))
        arm_render = QFrame(); arm_render.setObjectName("HighlightPanel"); arm_render.setFixedHeight(180)
        arm_v = QVBoxLayout(arm_render); arm_v.addWidget(QLabel("VISUAL RENDER"), 0, Qt.AlignCenter); right_lay.addWidget(arm_render)
        right_lay.addWidget(QLabel("TCP POSITION"))
        tcp_grid = QGridLayout(); tcp_grid.setSpacing(8)
        for i, axis in enumerate(["X", "Y", "Z", "RX", "RY", "RZ"]):
            box = QFrame(); box.setObjectName("HighlightPanel"); b_l = QHBoxLayout(box)
            b_l.addWidget(QLabel(axis)); v = QLabel("0.00"); v.setStyleSheet("color: #3b82f6;"); b_l.addWidget(v, 0, Qt.AlignRight)
            tcp_grid.addWidget(box, i // 2, i % 2)
        tcp_c = QWidget(); tcp_c.setLayout(tcp_grid); right_lay.addWidget(tcp_c)
        right_lay.addWidget(QLabel("JOINT ANGLES"))
        joint_scroll = QScrollArea(); joint_scroll.setWidgetResizable(True); joint_scroll.setStyleSheet("background:transparent; border:none;")
        joint_content = QWidget(); joint_list_lay = QVBoxLayout(joint_content); joint_list_lay.setSpacing(8)
        for j in ["J1", "J2", "J3", "J4", "J5", "J6"]:
            j_box = QFrame(); j_box.setObjectName("HighlightPanel"); j_lay = QHBoxLayout(j_box)
            j_lay.addWidget(QLabel(j)); v = QLabel("0.0°"); v.setStyleSheet("color: #10b981; font-weight: bold;"); j_lay.addWidget(v, 0, Qt.AlignRight)
            self.joint_labels_dict[j] = v; joint_list_lay.addWidget(j_box)
        joint_list_lay.addStretch(); joint_scroll.setWidget(joint_content); right_lay.addWidget(joint_scroll)

    def save_preset_dialog(self):
        dialog = QInputDialog(self)
        dialog.setWindowTitle("SAVE STATE")
        dialog.setLabelText("Enter Name:")
        dialog.setFixedSize(400, 200)
        dialog.setStyleSheet("background-color: #0c0e12; color: white; border: 1px solid #3b82f6; padding: 20px;")
        if dialog.exec() == QDialog.Accepted and dialog.textValue():
            new_p = {"id": len(self.presets_data)+1, "name": dialog.textValue().upper(), 
                     "joints": {"j1": 0, "j2": 0, "j3": 0, "j4": 0, "j5": 0, "j6": 0},
                     "tcp": {"x": 0, "y": 0, "z": 0, "rx": 0, "ry": 0, "rz": 0},
                     "createdAt": datetime.datetime.now().strftime("%d/%m/%Y, %H:%M:%S")}
            self.presets_data.append(new_p); self.refresh_preset_list()
            self.add_log(f"Preset '{new_p['name']}' saved", "SUCCESS", "SYS")

    def refresh_preset_list(self):
        for i in reversed(range(self.list_lay.count())): self.list_lay.itemAt(i).widget().setParent(None)
        st = self.search_bar.text().upper()
        for p in self.presets_data:
            if st in p['name']:
                item = QFrame(); item.setObjectName("PresetItem"); i_lay = QHBoxLayout(item)
                txt = QVBoxLayout(); txt.addWidget(QLabel(p['name'])); 
                d = QLabel(p['createdAt']); d.setStyleSheet("color:#475569; font-size:8px;"); txt.addWidget(d)
                i_lay.addLayout(txt); i_lay.addStretch()
                ld = QPushButton("LOAD"); ld.setFixedSize(50, 22); ld.setObjectName("ItemBtn")
                ld.clicked.connect(lambda: self.add_log(f"Loaded preset: {p['name']}", "INFO", "SYS"))
                dl = QPushButton("🗑"); dl.setFixedSize(30, 22); dl.setObjectName("DelBtn")
                dl.clicked.connect(lambda chk=False, pid=p['id']: self.delete_preset(pid))
                i_lay.addWidget(ld); i_lay.addWidget(dl); self.list_lay.addWidget(item)

    def delete_preset(self, pid): 
        self.presets_data = [p for p in self.presets_data if p['id'] != pid]; 
        self.refresh_preset_list()
        self.add_log(f"Preset deleted", "WARN", "SYS")

    def export_json(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export", "presets.json", "JSON (*.json)")
        if path:
            out = {"version": "1.0", "exportedAt": datetime.datetime.utcnow().isoformat()+"Z", "presets": self.presets_data}
            with open(path, 'w') as f: json.dump(out, f, indent=2)
            self.add_log("Presets exported to JSON successfully", "SUCCESS", "SYS")

    def import_json(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import", "", "JSON (*.json)")
        if path:
            try:
                with open(path, 'r') as f: data = json.load(f); self.presets_data = data.get("presets", []); self.refresh_preset_list()
                self.add_log("Presets imported successfully", "SUCCESS", "SYS")
            except: self.add_log("Failed to import JSON", "ERROR", "SYS")

    def update_joint_display(self, name, val):
        if name in self.joint_labels_dict: self.joint_labels_dict[name].setText(f"{val}°")
        if name in self.telemetry_labels_dict: self.telemetry_labels_dict[name].setText(f"{val}°")

    def apply_vibrant_styles(self):
        self.setStyleSheet("""
            #HighlightPanel { background-color: #0d1117; border: 1px solid #1e293b; border-radius: 4px; padding: 6px; }
            #HighlightPanel:hover { border: 1px solid #3b82f6; background-color: #141a22; }
            QLabel { color: #94a3b8; font-weight: bold; font-size: 10px; }
            QPushButton { color: white; font-weight: 900; border-radius: 4px; text-align: center; border: 1px solid rgba(255,255,255,0.05); font-size: 12px; }
            
            #HomeBtn_Dash { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #10b981, stop:1 #064e3b); }
            #SafeBtn_Dash { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f97316, stop:1 #9a3412); }
            #GripBtn_Dash { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ef4444, stop:1 #7f1d1d); }
            #HomeBtn_Dash:pressed, #SafeBtn_Dash:pressed, #GripBtn_Dash:pressed { padding-top: 5px; background: #000; }
            
            #LogFilterBtn { background: #1e293b; color: #94a3b8; font-size: 8px; border: 1px solid #334155; }
            #LogFilterBtn:hover { background: #3b82f6; color: white; }
            #LogEntry { background: transparent; border-bottom: 1px solid #1e293b; }
            
            #PresetActionBtn { background: #1e293b; color: #3b82f6; border: 1px solid #3b82f6; font-size: 8px; }
            #SearchBar { background: #080a0f; border: 1px solid #1e293b; color: white; padding: 4px; font-size: 10px; }
            #PresetItem { background: #080a0f; border: 1px solid #1e293b; border-radius: 4px; margin-bottom: 4px; padding: 4px; }
            #ItemBtn { background: #1e293b; color: #3b82f6; font-size: 8px; }
            #DelBtn { background: #450a0a; color: #ef4444; border: 1px solid #ef4444; }
        """)