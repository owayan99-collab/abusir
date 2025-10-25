import json
import sys
from datetime import datetime
from pathlib import Path
from uuid import uuid4
from PyQt6 import QtWidgets, QtCore, QtGui
import urllib.request
import urllib.error

DATA_PATH = Path(__file__).with_name("data.json")
CONFIG_PATH = Path(__file__).with_name("config.json")

# استخدم أحد الخيارات التالية:
# للتطوير المحلي:
# API_URL = "http://localhost:5000/api"
# للإنتاج على Render:
API_URL = "https://abusir.render.com/api"

# بيانات اعتماد تسجيل الدخول
LOGIN_CREDENTIALS = {
    "username": "ahmed",
    "password": "AHMED@2009"
}

class CircularButton(QtWidgets.QPushButton):
    """زر دائري مع animations و emojis"""
    def __init__(self, text, emoji="", parent=None, theme=None):
        super().__init__(parent)
        self.emoji = emoji
        self.theme = theme or {}
        self.setText(f"{emoji} {text}" if emoji else text)
        self.base_color = self.theme.get("primary", "#c41e3a")
        self.accent_color = self.theme.get("accent", "#ff6b6b")
        self.text_color = self.theme.get("text", "#f8fafc")
        self.primary_dark = self.theme.get("primary_dark", "#a01830")
        
        # إعداد الحجم والأسلوب
        self.setMinimumHeight(50)
        self.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.PointingHandCursor))
        
        # إنشاء animations
        self.scale_animation = QtCore.QPropertyAnimation(self, b"geometry")
        self.scale_animation.setDuration(150)
        self.scale_animation.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        
        self.apply_styles()
        
        # معالجات الأحداث
        self.pressed.connect(self.on_pressed)
        self.released.connect(self.on_released)
    
    def apply_styles(self):
        """تطبيق الأسلوب الدائري"""
        self.setStyleSheet(
            f"CircularButton {{"
            f"background: transparent;"
            f"color: {self.base_color};"
            f"border: 2px solid {self.base_color};"
            f"border-radius: 20px;"
            f"padding: 12px 24px;"
            f"font-size: 12px;"
            f"font-weight: bold;"
            f"transition: all 0.2s ease;"
            f"}}"
            f"CircularButton:hover {{"
            f"background: rgba(196, 30, 58, 0.2);"
            f"border: 2px solid {self.accent_color};"
            f"color: {self.accent_color};"
            f"}}"
            f"CircularButton:pressed {{"
            f"background: rgba(196, 30, 58, 0.3);"
            f"border: 2px solid {self.primary_dark};"
            f"color: {self.primary_dark};"
            f"}}"
        )
    
    def on_pressed(self):
        """تأثير عند الضغط على الزر"""
        self.animate_scale(0.95)
    
    def on_released(self):
        """تأثير عند إفراج الماوس"""
        self.animate_scale(1.0)
    
    def animate_scale(self, scale_factor):
        """تطبيق تأثير التكبير/التصغير"""
        current_geom = self.geometry()
        center_x = current_geom.x() + current_geom.width() / 2
        center_y = current_geom.y() + current_geom.height() / 2
        
        width = max(50, int(current_geom.width() * (1 / scale_factor)))
        height = max(50, int(current_geom.height() * (1 / scale_factor)))
        
        new_x = int(center_x - width / 2)
        new_y = int(center_y - height / 2)
        
        self.scale_animation.setStartValue(current_geom)
        self.scale_animation.setEndValue(QtCore.QRect(new_x, new_y, width, height))
        self.scale_animation.start()
    
    def enterEvent(self, event):
        """تأثير عند دخول الماوس"""
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """تأثير عند مغادرة الماوس"""
        super().leaveEvent(event)

class LoginWindow(QtWidgets.QDialog):
    """نافذة تسجيل الدخول"""
    login_successful = QtCore.pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("تسجيل الدخول - ابو صير")
        self.setFixedSize(520, 580)
        self.setWindowFlags(QtCore.Qt.WindowType.Dialog | QtCore.Qt.WindowType.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground)
        self.drag_position = None
        self.setup_theme()
        self.build_ui()
        self.load_credentials()
        self.center_on_screen()
    
    def setup_theme(self):
        self.theme = {
            "background": "#0a0f15",
            "surface": "#1a1f2e",
            "surface_alt": "#242d3a",
            "primary": "#c41e3a",
            "primary_dark": "#a01830",
            "accent": "#ff6b6b",
            "text": "#f8fafc",
            "muted": "#b0b8c8",
            "border": "#2a3642",
            "danger": "#ff4757"
        }
        self.load_cairo_font()
        self.setup_palette()
        self.apply_styles()
    
    def load_cairo_font(self):
        """تحميل خط Cairo Bold من ملف TTF"""
        font_path = Path(__file__).with_name("Cairo-Bold.ttf")
        if font_path.exists():
            font_id = QtGui.QFontDatabase.addApplicationFont(str(font_path))
            if font_id >= 0:
                font_families = QtGui.QFontDatabase.applicationFontFamilies(font_id)
                if font_families:
                    self.cairo_font_name = font_families[0]
                    self.cairo_font = QtGui.QFont(self.cairo_font_name, 10)
                    return
        self.cairo_font_name = "Arial"
        self.cairo_font = QtGui.QFont("Arial", 10)
    
    def setup_palette(self):
        palette = QtGui.QPalette()
        palette.setColor(QtGui.QPalette.ColorRole.Window, QtGui.QColor(self.theme["background"]))
        palette.setColor(QtGui.QPalette.ColorRole.WindowText, QtGui.QColor(self.theme["text"]))
        palette.setColor(QtGui.QPalette.ColorRole.Base, QtGui.QColor(self.theme["surface"]))
        palette.setColor(QtGui.QPalette.ColorRole.Text, QtGui.QColor(self.theme["text"]))
        palette.setColor(QtGui.QPalette.ColorRole.Button, QtGui.QColor(self.theme["primary"]))
        palette.setColor(QtGui.QPalette.ColorRole.ButtonText, QtGui.QColor("#0b1117"))
        self.setPalette(palette)
    
    def apply_styles(self):
        base = self.theme
        font_family = f"'{self.cairo_font_name}', 'Arial', sans-serif"
        self.setStyleSheet(
            f"QDialog{{background:transparent;color:{base['text']};font-family:{font_family};font-size:11px;}}"
            f"QLabel{{color:{base['text']};font-size:12px;font-family:{font_family};background:transparent;}}"
            f"QLineEdit{{background:{base['surface_alt']};color:{base['text']};border:2px solid {base['border']};border-radius:12px;padding:14px 16px;selection-background-color:{base['primary']};font-family:{font_family};font-size:12px;}}"
            f"QLineEdit:focus{{border:2px solid {base['primary']};background:{base['surface']};}}"
            f"QPushButton{{background:{base['primary']};color:{base['text']};border:2px solid {base['primary']};border-radius:14px;padding:14px 28px;font-family:{font_family};font-size:12px;font-weight:bold;}}"
            f"QPushButton:hover{{background:{base['accent']};border:2px solid {base['accent']};color:{base['text']};}}"
            f"QPushButton:pressed{{background:{base['primary_dark']};border:2px solid {base['primary_dark']};}}"
            f"QPushButton[role='secondary']{{background:transparent;border:2px solid {base['border']};color:{base['muted']};padding:12px 24px;border-radius:14px;}}"
            f"QPushButton[role='secondary']:hover{{background:rgba(196, 30, 58, 0.2);border:2px solid {base['primary']};color:{base['text']};}}"
        )
    
    def build_ui(self):
        # إنشاء الحاوية الرئيسية مع إطار دائري
        main_container = QtWidgets.QWidget()
        main_container.setStyleSheet(
            f"background-color: {self.theme['surface']}; "
            f"border-radius: 25px;"
        )
        
        main_layout = QtWidgets.QVBoxLayout()
        main_layout.setContentsMargins(50, 40, 50, 40)
        main_layout.setSpacing(12)
        
        # رأس النافذة مع زر الإغلاق
        header_layout = QtWidgets.QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 12)
        header_layout.setSpacing(8)
        
        # العنوان
        title = QtWidgets.QLabel("لوحة تحكم ابو صير")
        title.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        title.setWordWrap(True)
        title_font = QtGui.QFont(self.cairo_font_name, 20)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet(
            f"color:{self.theme['primary']};font-family:'{self.cairo_font_name}', 'Arial', sans-serif;font-size:20px;font-weight:bold;"
        )
        
        close_button = QtWidgets.QPushButton("❌")
        close_button.setProperty("role", "secondary")
        close_button.setMaximumSize(40, 40)
        close_button.setFont(QtGui.QFont(self.cairo_font_name, 18))
        close_button.setLayoutDirection(QtCore.Qt.LayoutDirection.LeftToRight)
        close_button.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.PointingHandCursor))
        close_button.clicked.connect(self.close)
        close_button.setStyleSheet(
            f"QPushButton{{background:transparent;border:none;color:{self.theme['danger']};border-radius:10px;font-size:18px;}}"
            f"QPushButton:hover{{background:rgba(255, 71, 87, 0.15);border:none;}}"
        )
        
        header_layout.addWidget(close_button)
        header_layout.addWidget(title, 1)
        header_layout.addSpacing(40)
        main_layout.addLayout(header_layout)
        
        # فاصل بصري
        separator = QtWidgets.QFrame()
        separator.setFrameShape(QtWidgets.QFrame.Shape.HLine)
        separator.setStyleSheet(f"background-color: {self.theme['border']}; border: none; height: 1px;")
        main_layout.addWidget(separator)
        
        # عنوان فرعي
        subtitle = QtWidgets.QLabel("تسجيل الدخول إلى النظام")
        subtitle.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        subtitle_font = QtGui.QFont(self.cairo_font_name, 14)
        subtitle.setFont(subtitle_font)
        subtitle.setStyleSheet(f"color:{self.theme['muted']};font-size:14px;")
        main_layout.addWidget(subtitle)
        
        main_layout.addSpacing(16)
        
        # حقل اسم المستخدم
        user_label = QtWidgets.QLabel("👤 اسم المستخدم")
        user_label.setFont(self.cairo_font)
        user_label.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        user_label.setStyleSheet(f"color:{self.theme['text']};font-size:12px;font-weight:bold;")
        main_layout.addWidget(user_label)
        
        self.username_input = QtWidgets.QLineEdit()
        self.username_input.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        self.username_input.setFont(self.cairo_font)
        self.username_input.setMinimumHeight(50)
        self.username_input.setPlaceholderText("أدخل اسم المستخدم...")
        main_layout.addWidget(self.username_input)
        
        # حقل كلمة المرور
        password_label = QtWidgets.QLabel("🔐 كلمة المرور")
        password_label.setFont(self.cairo_font)
        password_label.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        password_label.setStyleSheet(f"color:{self.theme['text']};font-size:12px;font-weight:bold;")
        main_layout.addWidget(password_label)
        
        self.password_input = QtWidgets.QLineEdit()
        self.password_input.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        self.password_input.setFont(self.cairo_font)
        self.password_input.setMinimumHeight(50)
        self.password_input.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("أدخل كلمة المرور...")
        main_layout.addWidget(self.password_input)
        
        # رسالة الخطأ
        self.error_message = QtWidgets.QLabel("")
        self.error_message.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.error_message.setStyleSheet(f"color:{self.theme['danger']};font-size:11px;font-weight:bold;")
        self.error_message.setFont(self.cairo_font)
        main_layout.addWidget(self.error_message)
        
        main_layout.addSpacing(8)
        
        # أزرار الإجراء
        buttons_layout = QtWidgets.QHBoxLayout()
        buttons_layout.setSpacing(16)
        
        # زر تسجيل الدخول
        login_button = QtWidgets.QPushButton("🔓 تسجيل الدخول")
        login_button.setFont(self.cairo_font)
        login_button.setMinimumHeight(50)
        login_button.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.PointingHandCursor))
        login_button.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        login_button.clicked.connect(self.attempt_login)
        login_button.setStyleSheet(
            f"QPushButton{{background:transparent;border:2px solid {self.theme['primary']};color:{self.theme['primary']};border-radius:20px;padding:12px 24px;font-size:12px;font-weight:bold;}}"
            f"QPushButton:hover{{background:rgba(196, 30, 58, 0.2);border:2px solid {self.theme['accent']};color:{self.theme['accent']};}}"
        )
        buttons_layout.addWidget(login_button)
        
        # زر الخروج
        exit_button = QtWidgets.QPushButton("❌ خروج")
        exit_button.setProperty("role", "secondary")
        exit_button.setFont(self.cairo_font)
        exit_button.setMinimumHeight(50)
        exit_button.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.PointingHandCursor))
        exit_button.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        exit_button.clicked.connect(self.reject)
        buttons_layout.addWidget(exit_button)
        
        main_layout.addLayout(buttons_layout)
        
        main_layout.addSpacing(12)
        
        # Checkbox تذكر بيانات الدخول
        self.remember_checkbox = QtWidgets.QCheckBox("✓ تذكر اسم المستخدم وكلمة المرور")
        self.remember_checkbox.setFont(self.cairo_font)
        self.remember_checkbox.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        self.remember_checkbox.setStyleSheet(
            f"QCheckBox{{color:{self.theme['text']};font-size:11px;background:transparent;}}"
            f"QCheckBox::indicator{{width:18px;height:18px;border:2px solid {self.theme['border']};border-radius:4px;background:{self.theme['surface_alt']};margin-right:6px;}}"
            f"QCheckBox::indicator:checked{{background:{self.theme['primary']};border:2px solid {self.theme['primary']};image:url();color:{self.theme['text']};}}"
            f"QCheckBox::indicator:hover{{border:2px solid {self.theme['primary']};}}"
        )
        main_layout.addWidget(self.remember_checkbox)
        
        main_container.setLayout(main_layout)
        
        # إنشاء التخطيط الرئيسي للحوار
        dialog_layout = QtWidgets.QVBoxLayout()
        dialog_layout.setContentsMargins(20, 20, 20, 20)
        dialog_layout.addWidget(main_container)
        self.setLayout(dialog_layout)
    
    def load_credentials(self):
        """تحميل بيانات الدخول المحفوظة"""
        try:
            if DATA_PATH.exists():
                with open(DATA_PATH, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    saved_creds = data.get("saved_credentials", {})
                    
                    if saved_creds.get("remember"):
                        username = saved_creds.get("username", "")
                        password = saved_creds.get("password", "")
                        self.username_input.setText(username)
                        self.password_input.setText(password)
                        self.remember_checkbox.setChecked(True)
        except Exception as e:
            print(f"خطأ في تحميل البيانات المحفوظة: {e}")
    
    def save_credentials(self):
        """حفظ بيانات الدخول"""
        try:
            data = {}
            if DATA_PATH.exists():
                with open(DATA_PATH, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            
            if self.remember_checkbox.isChecked():
                data["saved_credentials"] = {
                    "username": self.username_input.text().strip(),
                    "password": self.password_input.text(),
                    "remember": True
                }
            else:
                data["saved_credentials"] = {
                    "remember": False
                }
            
            with open(DATA_PATH, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"خطأ في حفظ البيانات: {e}")
    
    def attempt_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if username == LOGIN_CREDENTIALS["username"] and password == LOGIN_CREDENTIALS["password"]:
            self.error_message.setText("")
            self.save_credentials()
            self.login_successful.emit()
            self.accept()
        else:
            self.error_message.setText("بيانات الدخول غير صحيحة")
            self.password_input.clear()
            self.username_input.setFocus()
    
    def center_on_screen(self):
        """توسيط النافذة على الشاشة"""
        screen = QtGui.QGuiApplication.primaryScreen().geometry()
        window_geometry = self.frameGeometry()
        window_geometry.moveCenter(screen.center())
        self.move(window_geometry.topLeft())
    
    def keyPressEvent(self, event):
        if event.key() == QtCore.Qt.Key.Key_Return:
            self.attempt_login()
        else:
            super().keyPressEvent(event)

class AbuSirManager(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("لوحة تحكم ابو صير")
        self.setFixedSize(900, 600)
        self.setWindowFlags(QtCore.Qt.WindowType.Dialog | QtCore.Qt.WindowType.FramelessWindowHint)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground)
        self.drag_position = None
        self.data = {"settings": {}, "products": [], "doctors": [], "news": [], "requests": []}
        self.theme = {
            "background": "#0a0f15",
            "surface": "#1a1f2e",
            "surface_alt": "#242d3a",
            "primary": "#c41e3a",
            "primary_dark": "#a01830",
            "accent": "#ff6b6b",
            "text": "#f8fafc",
            "muted": "#b0b8c8",
            "border": "#2a3642",
            "danger": "#ff4757"
        }
        self.load_cairo_font()
        self.load_data()
        self.normalize_requests()
        self.setup_palette()
        self.build_ui()
        self.refresh_all()
    
    def load_cairo_font(self):
        """تحميل خط Cairo Regular من ملف TTF"""
        font_path = Path(__file__).with_name("Cairo-Regular.ttf")
        if font_path.exists():
            font_id = QtGui.QFontDatabase.addApplicationFont(str(font_path))
            if font_id >= 0:
                font_families = QtGui.QFontDatabase.applicationFontFamilies(font_id)
                if font_families:
                    self.cairo_font_name = font_families[0]
                    self.cairo_font = QtGui.QFont(self.cairo_font_name, 10)
                    return
        self.cairo_font_name = "Arial"
        self.cairo_font = QtGui.QFont("Arial", 10)

    def setup_palette(self):
        palette = QtGui.QPalette()
        palette.setColor(QtGui.QPalette.ColorRole.Window, QtGui.QColor(self.theme["background"]))
        palette.setColor(QtGui.QPalette.ColorRole.WindowText, QtGui.QColor(self.theme["text"]))
        palette.setColor(QtGui.QPalette.ColorRole.Base, QtGui.QColor(self.theme["surface"]))
        palette.setColor(QtGui.QPalette.ColorRole.AlternateBase, QtGui.QColor(self.theme["surface_alt"]))
        palette.setColor(QtGui.QPalette.ColorRole.Text, QtGui.QColor(self.theme["text"]))
        palette.setColor(QtGui.QPalette.ColorRole.Button, QtGui.QColor(self.theme["primary"]))
        palette.setColor(QtGui.QPalette.ColorRole.ButtonText, QtGui.QColor("#0b1117"))
        palette.setColor(QtGui.QPalette.ColorRole.Highlight, QtGui.QColor(self.theme["accent"]))
        palette.setColor(QtGui.QPalette.ColorRole.HighlightedText, QtGui.QColor("#0b1117"))
        palette.setColor(QtGui.QPalette.ColorRole.ToolTipBase, QtGui.QColor(self.theme["surface_alt"]))
        palette.setColor(QtGui.QPalette.ColorRole.ToolTipText, QtGui.QColor(self.theme["text"]))
        self.setPalette(palette)

    def build_ui(self):
        # الحاوية الرئيسية مع الإطار الدائري
        main_container = QtWidgets.QWidget()
        main_container.setStyleSheet(
            f"background-color: {self.theme['surface']}; "
            f"border-radius: 25px;"
        )
        
        main_layout = QtWidgets.QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(12)
        
        # رأس النافذة مع زر الخروج
        header_layout = QtWidgets.QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 12)
        header_layout.setSpacing(8)
        
        # العنوان
        header = QtWidgets.QLabel("لوحة التحكم المركزية")
        header.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        header_font = QtGui.QFont(self.cairo_font_name, 18)
        header_font.setBold(True)
        header.setFont(header_font)
        header.setStyleSheet(
            f"color:{self.theme['primary']};font-family:'{self.cairo_font_name}', 'Arial', sans-serif;font-size:18px;font-weight:bold;"
        )
        
        close_button = QtWidgets.QPushButton("❌ خروج")
        close_button.setProperty("role", "secondary")
        close_button.setFont(QtGui.QFont(self.cairo_font_name, 10))
        close_button.setMinimumHeight(40)
        close_button.setMinimumWidth(100)
        close_button.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        close_button.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.PointingHandCursor))
        close_button.clicked.connect(self.close)
        close_button.setStyleSheet(
            f"QPushButton{{background:transparent;border:none;color:{self.theme['danger']};border-radius:10px;font-size:11px;}}"
            f"QPushButton:hover{{background:rgba(255, 71, 87, 0.15);border:none;}}"
        )
        
        header_layout.addWidget(close_button)
        header_layout.addWidget(header, 1)
        header_layout.addSpacing(40)
        main_layout.addLayout(header_layout)
        
        # فاصل بصري
        separator = QtWidgets.QFrame()
        separator.setFrameShape(QtWidgets.QFrame.Shape.HLine)
        separator.setStyleSheet(f"background-color: {self.theme['border']}; border: none; height: 1px;")
        main_layout.addWidget(separator)
        
        # الـ tabs
        self.tabs = QtWidgets.QTabWidget()
        self.tabs.setMovable(False)
        self.tabs.setDocumentMode(True)
        self.tabs.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        main_layout.addWidget(self.tabs)
        
        main_container.setLayout(main_layout)
        
        # إنشاء central widget
        central_widget = QtWidgets.QWidget()
        central_layout = QtWidgets.QVBoxLayout()
        central_layout.setContentsMargins(20, 20, 20, 20)
        central_layout.addWidget(main_container)
        central_widget.setLayout(central_layout)
        self.setCentralWidget(central_widget)
        
        self.build_products_tab()
        self.build_doctors_tab()
        self.build_news_tab()
        self.build_settings_tab()
        self.apply_base_styles()
        self.apply_font_to_all_widgets()
        self.center_on_screen()

    def apply_base_styles(self):
        base = self.theme
        font_family = f"'{self.cairo_font_name}', 'Arial', sans-serif"
        self.setFont(self.cairo_font)
        self.setStyleSheet(
            f"QMainWindow{{background:transparent;color:{base['text']};font-family:{font_family};font-size:10px;}}"
            f"QWidget{{background:transparent;color:{base['text']};font-family:{font_family};font-size:10px;}}"
            f"QLabel{{color:{base['text']};font-size:13px;font-family:{font_family};direction:rtl;background:transparent;}}"
            f"QGroupBox{{background:{base['surface_alt']};border:2px solid {base['border']};border-radius:15px;margin-top:14px;padding:16px;font-family:{font_family};font-size:10px;}}"
            f"QGroupBox::title{{subcontrol-origin:margin;left:10px;padding:0 3px;color:{base['primary']};font-size:12px;font-weight:bold;}}"
            f"QFrame{{background:transparent;border:none;border-radius:0;}}"
            f"QLineEdit,QPlainTextEdit,QTextEdit,QComboBox,QSpinBox{{background:{base['surface_alt']};color:{base['text']};border:2px solid {base['border']};border-radius:12px;padding:8px 12px;selection-background-color:{base['primary']};selection-color:{base['text']};font-family:{font_family};font-size:11px;min-height:32px;}}"
            f"QLineEdit:focus,QPlainTextEdit:focus,QTextEdit:focus,QComboBox:focus,QSpinBox:focus{{border:2px solid {base['primary']};background:{base['surface']};color:{base['text']};}}"
            f"QPlainTextEdit{{padding:12px;}}"
            f"QComboBox{{combobox-popup:0;}}"
            f"QComboBox::drop-down{{width:32px;border:none;background:transparent;}}"
            f"QComboBox QAbstractItemView{{background:{base['surface']};color:{base['text']};selection-background-color:{base['primary']};selection-color:{base['text']};font-family:{font_family};font-size:10px;border:1px solid {base['border']};}}"
            f"QTableWidget{{background:{base['surface']};alternate-background-color:rgba(196, 30, 58, 0.08);color:{base['text']};gridline-color:{base['border']};selection-background-color:{base['primary']};selection-color:{base['text']};font-size:11px;font-family:{font_family};border:1px solid {base['border']};border-radius:12px;}}"
            f"QHeaderView::section{{background: linear-gradient(135deg, {base['primary_dark']}, {base['primary']});color:{base['text']};border:1px solid {base['primary']};padding:10px;font-family:{font_family};font-size:11px;font-weight:bold;border-radius:0;}}"
            f"QScrollBar:vertical{{background:{base['surface']};width:14px;margin:4px;}}"
            f"QScrollBar::handle:vertical{{background:{base['surface_alt']};border-radius:7px;margin:4px 2px;}}"
            f"QScrollBar::handle:vertical:hover{{background:{base['primary']};}}"
            f"QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{{background:transparent;height:0;}}"
            f"QToolBar{{background:transparent;border:none;padding:10px 16px;spacing:12px;margin:0;}}"
            f"QToolButton{{background:{base['primary']};color:{base['text']};border:2px solid {base['primary']};border-radius:12px;padding:8px 16px;font-family:{font_family};direction:rtl;font-size:10px;font-weight:bold;}}"
            f"QToolButton:hover{{background:{base['accent']};border:2px solid {base['accent']};color:{base['text']};}}"
            f"QToolButton:pressed{{background:{base['primary_dark']};border:2px solid {base['primary_dark']};}}"
            f"QPushButton{{background:{base['primary']};color:{base['text']};border:2px solid {base['primary']};border-radius:12px;padding:10px 18px;font-family:{font_family};direction:rtl;font-size:10px;font-weight:bold;}}"
            f"QPushButton:hover{{background:{base['accent']};border:2px solid {base['accent']};color:{base['text']};}}"
            f"QPushButton:pressed{{background:{base['primary_dark']};border:2px solid {base['primary_dark']};}}"
            f"QPushButton[role='secondary']{{background:transparent;border:2px solid {base['border']};color:{base['muted']};direction:rtl;font-size:10px;border-radius:12px;}}"
            f"QPushButton[role='secondary']:hover{{background:rgba(196, 30, 58, 0.15);border:2px solid {base['primary']};color:{base['text']};}}"
            f"QPushButton[role='accent']{{background:{base['accent']};color:{base['text']};border:2px solid {base['accent']};direction:rtl;font-size:10px;border-radius:12px;}}"
            f"QPushButton[role='accent']:hover{{background:{base['primary']};border:2px solid {base['primary']};color:{base['text']};}}"
            f"QPushButton[role='danger']{{background:{base['danger']};color:{base['text']};border:2px solid {base['danger']};direction:rtl;font-size:10px;border-radius:12px;}}"
            f"QPushButton[role='danger']:hover{{background:rgba(255, 71, 87, 0.8);border:2px solid rgba(255, 71, 87, 0.8);}}"
            f"QTabWidget::pane{{border:none;border-radius:12px;background:{base['surface']};}}"
            f"QTabBar::tab{{background:{base['surface_alt']};padding:10px 18px;font-size:12px;color:{base['muted']};border-radius:12px;margin:3px 2px;font-family:{font_family};border:1px solid {base['border']};}}"
            f"QTabBar::tab:selected{{background:{base['primary']};color:{base['text']};font-weight:bold;border:1px solid {base['primary']};}}"
            f"QTabBar::tab:hover{{background:rgba(196, 30, 58, 0.5);color:{base['text']};}}"
        )
    
    def apply_font_to_all_widgets(self):
        """تطبيق خط Cairo على جميع الـ widgets"""
        def apply_to_children(widget):
            widget.setFont(self.cairo_font)
            for child in widget.findChildren(QtWidgets.QWidget):
                child.setFont(self.cairo_font)
        apply_to_children(self)
    
    def center_on_screen(self):
        """توسيط النافذة على الشاشة"""
        screen = QtGui.QGuiApplication.primaryScreen().geometry()
        window_geometry = self.frameGeometry()
        window_geometry.moveCenter(screen.center())
        self.move(window_geometry.topLeft())

    def normalize_requests(self):
        normalized = []
        for entry in self.data.get("requests", []):
            created_at = entry.get("createdAt")
            timestamp = self.parse_timestamp(created_at)
            normalized.append({
                "id": entry.get("id") or f"r{uuid4().hex[:8]}",
                "type": entry.get("type", "طلب"),
                "subtype": entry.get("subtype", ""),
                "summary": entry.get("summary", ""),
                "createdAt": timestamp.isoformat()
            })
        normalized.sort(key=lambda item: self.parse_timestamp(item.get("createdAt")), reverse=True)
        self.data["requests"] = normalized

    def parse_timestamp(self, value):
        if not value:
            return datetime.now()
        if isinstance(value, datetime):
            return value
        try:
            return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            try:
                return datetime.strptime(str(value), "%Y-%m-%d %H:%M")
            except ValueError:
                return datetime.now()

    def format_timestamp(self, value):
        return self.parse_timestamp(value).strftime("%Y-%m-%d %H:%M")

    def create_button(self, text, role="primary", emoji=""):
        """إنشاء زر دائري مع emoji وanimations"""
        button = CircularButton(text, emoji=emoji, theme=self.theme)
        button.setProperty("role", role)
        button.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        button.setFont(self.cairo_font)
        button.style().unpolish(button)
        button.style().polish(button)
        return button

    def create_scrollable_tab(self):
        tab = QtWidgets.QWidget()
        tab.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        outer_layout = QtWidgets.QVBoxLayout()
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        content = QtWidgets.QWidget()
        content.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(16)
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        content.setLayout(layout)
        scroll.setWidget(content)
        outer_layout.addWidget(scroll)
        tab.setLayout(outer_layout)
        return tab, layout

    def build_toolbar(self):
        toolbar = QtWidgets.QToolBar()
        toolbar.setMovable(False)
        toolbar.setIconSize(QtCore.QSize(24, 24))
        toolbar.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextOnly)
        toolbar.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        save_action = QtGui.QAction("حفظ", self)
        save_action.triggered.connect(self.save_and_notify)
        reload_action = QtGui.QAction("إعادة التحميل", self)
        reload_action.triggered.connect(self.reload_data)
        toolbar.addAction(save_action)
        toolbar.addAction(reload_action)
        toolbar.addSeparator()
        exit_action = QtGui.QAction("إغلاق", self)
        exit_action.triggered.connect(self.close)
        toolbar.addAction(exit_action)
        self.addToolBar(toolbar)

    def build_products_tab(self):
        tab, layout = self.create_scrollable_tab()
        table_frame = QtWidgets.QFrame()
        table_frame.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        table_layout = QtWidgets.QVBoxLayout()
        table_layout.setContentsMargins(10, 10, 10, 10)
        table_layout.setSpacing(0)
        self.product_table = QtWidgets.QTableWidget()
        self.product_table.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        self.product_table.setColumnCount(7)
        self.product_table.setHorizontalHeaderLabels(["المعرف", "اسم المنتج", "التصنيف", "السعر", "البائع", "التواصل", "المكان"])
        self.product_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.product_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.product_table.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.product_table.setAlternatingRowColors(True)
        self.product_table.setMinimumHeight(220)
        self.product_table.horizontalHeader().setDefaultAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.product_table.verticalHeader().setVisible(False)
        self.product_table.itemSelectionChanged.connect(self.on_product_select)
        table_layout.addWidget(self.product_table)
        table_frame.setLayout(table_layout)
        layout.addWidget(table_frame)
        form_group = QtWidgets.QGroupBox("بيانات المنتج")
        form_layout = QtWidgets.QGridLayout()
        form_layout.setContentsMargins(12, 12, 12, 12)
        form_layout.setHorizontalSpacing(14)
        form_layout.setVerticalSpacing(12)
        self.product_fields = {
            "name": QtWidgets.QLineEdit(),
            "category": QtWidgets.QLineEdit(),
            "price": QtWidgets.QLineEdit(),
            "seller": QtWidgets.QLineEdit(),
            "contact": QtWidgets.QLineEdit(),
            "location": QtWidgets.QLineEdit(),
            "image": QtWidgets.QLineEdit()
        }
        labels = {
            "name": "اسم المنتج",
            "category": "التصنيف",
            "price": "السعر",
            "seller": "اسم البائع",
            "contact": "رقم التواصل",
            "location": "مكان التواجد",
            "image": "رابط الصورة"
        }
        positions = [(0, 0), (0, 2), (0, 4), (1, 0), (1, 2), (1, 4), (2, 0)]
        for (key, label), pos in zip(labels.items(), positions):
            label_widget = QtWidgets.QLabel(label)
            form_layout.addWidget(label_widget, pos[0], pos[1])
            field = self.product_fields[key]
            field.setFixedHeight(32)
            form_layout.addWidget(field, pos[0], pos[1] + 1)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        buttons = QtWidgets.QHBoxLayout()
        buttons.setSpacing(12)
        buttons.setDirection(QtWidgets.QBoxLayout.Direction.RightToLeft)
        save_btn = self.create_button("حفظ التغييرات", "accent", "💾")
        add_btn = self.create_button("إضافة", "primary", "➕")
        update_btn = self.create_button("تحديث", "primary", "🔄")
        delete_btn = self.create_button("حذف", "danger", "🗑️")
        delete_all_btn = self.create_button("حذف الكل", "danger", "💥")
        clear_btn = self.create_button("تفريغ الحقول", "secondary", "🧹")
        buttons.addWidget(save_btn)
        buttons.addWidget(add_btn)
        buttons.addWidget(update_btn)
        buttons.addWidget(delete_btn)
        buttons.addWidget(delete_all_btn)
        buttons.addWidget(clear_btn)
        buttons.addStretch()
        layout.addLayout(buttons)
        save_btn.clicked.connect(self.save_and_notify)
        add_btn.clicked.connect(self.add_product)
        update_btn.clicked.connect(self.update_product)
        delete_btn.clicked.connect(self.delete_product)
        delete_all_btn.clicked.connect(self.delete_all_products)
        clear_btn.clicked.connect(self.clear_product_form)
        self.tabs.addTab(tab, "سوق القرية")

    def build_doctors_tab(self):
        tab, layout = self.create_scrollable_tab()
        table_frame = QtWidgets.QFrame()

        table_frame.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        table_layout = QtWidgets.QVBoxLayout()
        table_layout.setContentsMargins(10, 10, 10, 10)
        table_layout.setSpacing(0)

        self.doctor_table = QtWidgets.QTableWidget()
        self.doctor_table.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        self.doctor_table.setColumnCount(6)
        self.doctor_table.setHorizontalHeaderLabels(["المعرف", "اسم الطبيب", "التخصص", "الهاتف", "عنوان العيادة", "مواعيد العمل"])
        self.doctor_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.doctor_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.doctor_table.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.doctor_table.setAlternatingRowColors(True)
        self.doctor_table.setMinimumHeight(220)

        self.doctor_table.horizontalHeader().setDefaultAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.doctor_table.verticalHeader().setVisible(False)
        self.doctor_table.itemSelectionChanged.connect(self.on_doctor_select)
        table_layout.addWidget(self.doctor_table)
        table_frame.setLayout(table_layout)
        layout.addWidget(table_frame)
        form_group = QtWidgets.QGroupBox("بيانات الطبيب")

        form_layout = QtWidgets.QGridLayout()
        form_layout.setContentsMargins(12, 12, 12, 12)
        form_layout.setHorizontalSpacing(14)
        form_layout.setVerticalSpacing(12)
        self.doctor_fields = {
            "name": QtWidgets.QLineEdit(),
            "specialty": QtWidgets.QLineEdit(),
            "phone": QtWidgets.QLineEdit(),
            "clinicAddress": QtWidgets.QLineEdit(),
            "workingHours": QtWidgets.QLineEdit()
        }
        labels = {
            "name": "الاسم الكامل",
            "specialty": "التخصص",
            "phone": "رقم الموبايل",
            "clinicAddress": "عنوان العيادة",
            "workingHours": "مواعيد العمل"
        }
        positions = [(0, 0), (0, 2), (1, 0), (1, 2), (2, 0)]
        for (key, label), pos in zip(labels.items(), positions):
            label_widget = QtWidgets.QLabel(label)

            form_layout.addWidget(label_widget, pos[0], pos[1])
            field = self.doctor_fields[key]

            field.setFixedHeight(32)
            form_layout.addWidget(field, pos[0], pos[1] + 1)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        buttons = QtWidgets.QHBoxLayout()
        buttons.setSpacing(12)
        buttons.setDirection(QtWidgets.QBoxLayout.Direction.RightToLeft)
        save_btn = self.create_button("حفظ التغييرات", "accent", "💾")
        add_btn = self.create_button("إضافة", "primary", "➕")
        update_btn = self.create_button("تحديث", "primary", "🔄")
        delete_btn = self.create_button("حذف", "danger", "🗑️")
        delete_all_btn = self.create_button("حذف الكل", "danger", "💥")
        clear_btn = self.create_button("تفريغ الحقول", "secondary", "🧹")
        buttons.addWidget(save_btn)
        buttons.addWidget(add_btn)
        buttons.addWidget(update_btn)
        buttons.addWidget(delete_btn)
        buttons.addWidget(delete_all_btn)
        buttons.addWidget(clear_btn)
        buttons.addStretch()
        layout.addLayout(buttons)
        save_btn.clicked.connect(self.save_and_notify)
        add_btn.clicked.connect(self.add_doctor)
        update_btn.clicked.connect(self.update_doctor)
        delete_btn.clicked.connect(self.delete_doctor)
        delete_all_btn.clicked.connect(self.delete_all_doctors)
        clear_btn.clicked.connect(self.clear_doctor_form)
        self.tabs.addTab(tab, "دكاترة ابو صير")

    def build_news_tab(self):
        tab, layout = self.create_scrollable_tab()
        table_frame = QtWidgets.QFrame()

        table_frame.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        table_layout = QtWidgets.QVBoxLayout()
        table_layout.setContentsMargins(10, 10, 10, 10)
        table_layout.setSpacing(0)

        self.news_table = QtWidgets.QTableWidget()
        self.news_table.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        self.news_table.setColumnCount(5)
        self.news_table.setHorizontalHeaderLabels(["المعرف", "العنوان", "التصنيف", "النبذة", "رابط الصورة"])
        self.news_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.news_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.news_table.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.news_table.setAlternatingRowColors(True)
        self.news_table.setMinimumHeight(220)

        self.news_table.horizontalHeader().setDefaultAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.news_table.verticalHeader().setVisible(False)
        self.news_table.itemSelectionChanged.connect(self.on_news_select)
        table_layout.addWidget(self.news_table)
        table_frame.setLayout(table_layout)
        layout.addWidget(table_frame)
        form_group = QtWidgets.QGroupBox("تفاصيل الخبر")

        form_layout = QtWidgets.QGridLayout()
        form_layout.setContentsMargins(12, 12, 12, 12)
        form_layout.setHorizontalSpacing(14)
        form_layout.setVerticalSpacing(12)
        self.news_fields = {
            "title": QtWidgets.QLineEdit(),
            "category": QtWidgets.QComboBox(),
            "image": QtWidgets.QLineEdit()
        }
        for field in self.news_fields.values():
            if hasattr(field, 'setLayoutDirection'):
                field.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
        self.news_fields["category"].addItems(["أخبار عامة", "تهاني", "تعازي"])
        self.news_fields["category"].setEditable(False)
        self.news_fields["category"].setMinimumHeight(38)
        self.news_excerpt = QtWidgets.QPlainTextEdit()

        self.news_content = QtWidgets.QPlainTextEdit()

        self.news_excerpt.setFixedHeight(80)
        self.news_content.setFixedHeight(130)
        label1 = QtWidgets.QLabel("عنوان الخبر")

        label2 = QtWidgets.QLabel("التصنيف")

        label3 = QtWidgets.QLabel("نبذة مختصرة")

        label4 = QtWidgets.QLabel("النص الكامل")

        label5 = QtWidgets.QLabel("رابط الصورة")

        form_layout.addWidget(label1, 0, 0)
        form_layout.addWidget(self.news_fields["title"], 0, 1)
        form_layout.addWidget(label2, 0, 2)
        form_layout.addWidget(self.news_fields["category"], 0, 3)
        form_layout.addWidget(label3, 1, 0)
        form_layout.addWidget(self.news_excerpt, 1, 1, 1, 3)
        form_layout.addWidget(label4, 2, 0)
        form_layout.addWidget(self.news_content, 2, 1, 1, 3)
        form_layout.addWidget(label5, 3, 0)
        form_layout.addWidget(self.news_fields["image"], 3, 1, 1, 3)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        buttons = QtWidgets.QHBoxLayout()
        buttons.setSpacing(12)
        buttons.setDirection(QtWidgets.QBoxLayout.Direction.RightToLeft)
        save_btn = self.create_button("حفظ التغييرات", "accent", "💾")
        add_btn = self.create_button("إضافة", "primary", "➕")
        update_btn = self.create_button("تحديث", "primary", "🔄")
        delete_btn = self.create_button("حذف", "danger", "🗑️")
        delete_all_btn = self.create_button("حذف الكل", "danger", "💥")
        clear_btn = self.create_button("تفريغ الحقول", "secondary", "🧹")
        buttons.addWidget(save_btn)
        buttons.addWidget(add_btn)
        buttons.addWidget(update_btn)
        buttons.addWidget(delete_btn)
        buttons.addWidget(delete_all_btn)
        buttons.addWidget(clear_btn)
        buttons.addStretch()
        layout.addLayout(buttons)
        save_btn.clicked.connect(self.save_and_notify)
        add_btn.clicked.connect(self.add_news)
        update_btn.clicked.connect(self.update_news)
        delete_btn.clicked.connect(self.delete_news)
        delete_all_btn.clicked.connect(self.delete_all_news)
        clear_btn.clicked.connect(self.clear_news_form)
        tab.setLayout(layout)
        self.tabs.addTab(tab, "الأخبار والتهاني")

    def build_settings_tab(self):
        tab, layout = self.create_scrollable_tab()
        self.settings_fields = {
            "siteName": QtWidgets.QLineEdit(),
            "tagline": QtWidgets.QLineEdit(),
            "primaryColor": QtWidgets.QLineEdit(),
            "secondaryColor": QtWidgets.QLineEdit(),
            "accentColor": QtWidgets.QLineEdit(),
            "textColor": QtWidgets.QLineEdit(),
            "heroImage": QtWidgets.QLineEdit(),
            "bannerImage": QtWidgets.QLineEdit()
        }
        for field in self.settings_fields.values():
            pass
        info_group = QtWidgets.QGroupBox("إعدادات الهوية")

        form = QtWidgets.QGridLayout()
        form.setContentsMargins(16, 16, 16, 16)
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(14)
        labels = {
            "siteName": "اسم الموقع",
            "tagline": "الشعار النصي",
            "primaryColor": "اللون الأساسي",
            "secondaryColor": "اللون الثانوي",
            "accentColor": "لون التمييز",
            "textColor": "لون النص",
            "heroImage": "صورة البانر الرئيسية",
            "bannerImage": "🖼️ صورة البانر - رابط الصورة"
        }
        row = 0
        for key, label in labels.items():
            label_widget = QtWidgets.QLabel(label)

            form.addWidget(label_widget, row, 0)
            field = self.settings_fields[key]

            field.setFixedHeight(32)
            form.addWidget(field, row, 1)
            row += 1
        info_group.setLayout(form)
        layout.addWidget(info_group)
        buttons = QtWidgets.QHBoxLayout()
        buttons.setSpacing(12)
        buttons.setDirection(QtWidgets.QBoxLayout.Direction.RightToLeft)
        save_btn = self.create_button("حفظ الإعدادات", "accent", "⚙️")
        buttons.addWidget(save_btn)
        buttons.addStretch()
        layout.addLayout(buttons)
        layout.addStretch()
        save_btn.clicked.connect(self.save_settings)
        tab.setLayout(layout)
        self.tabs.addTab(tab, "التصميم والإعدادات")

    def load_data(self):
        if DATA_PATH.exists():
            try:
                with DATA_PATH.open("r", encoding="utf-8") as file:
                    self.data = json.load(file)
            except Exception:
                self.data = {"settings": {}, "products": [], "doctors": [], "news": [], "requests": []}
        self.data.setdefault("settings", {})
        self.data.setdefault("products", [])
        self.data.setdefault("doctors", [])
        self.data.setdefault("news", [])
        self.data.setdefault("requests", [])

    def reload_data(self):
        self.load_data()
        self.refresh_all()

    def save_data(self):
        with DATA_PATH.open("w", encoding="utf-8") as file:
            json.dump(self.data, file, ensure_ascii=False, indent=2)

    def save_and_notify(self):
        self.save_data()
        QtWidgets.QMessageBox.information(self, "تم الحفظ", "تم حفظ التغييرات بنجاح")

    def refresh_all(self):
        self.refresh_products_table()
        self.refresh_doctors_table()
        self.refresh_news_table()
        self.load_settings_fields()

    def refresh_products_table(self):
        table = self.product_table
        table.setRowCount(0)
        for product in self.data["products"]:
            row = table.rowCount()
            table.insertRow(row)
            items = [product.get("id", ""), product.get("name", ""), product.get("category", ""), product.get("price", ""), product.get("seller", ""), product.get("contact", ""), product.get("location", "")]
            for col, value in enumerate(items):
                item = QtWidgets.QTableWidgetItem(value)
                item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                if col == 0:
                    item.setFlags(QtCore.Qt.ItemFlag.ItemIsSelectable | QtCore.Qt.ItemFlag.ItemIsEnabled)
                table.setItem(row, col, item)
        table.setColumnHidden(0, True)
        table.clearSelection()
        self.clear_product_form()

    def refresh_doctors_table(self):
        table = self.doctor_table
        table.setRowCount(0)
        for doctor in self.data["doctors"]:
            row = table.rowCount()
            table.insertRow(row)
            items = [doctor.get("id", ""), doctor.get("name", ""), doctor.get("specialty", ""), doctor.get("phone", ""), doctor.get("clinicAddress", ""), doctor.get("workingHours", "")]
            for col, value in enumerate(items):
                item = QtWidgets.QTableWidgetItem(value)
                item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                table.setItem(row, col, item)
        table.setColumnHidden(0, True)
        table.clearSelection()
        self.clear_doctor_form()

    def refresh_news_table(self):
        table = self.news_table
        table.setRowCount(0)
        for article in self.data["news"]:
            row = table.rowCount()
            table.insertRow(row)
            items = [article.get("id", ""), article.get("title", ""), article.get("category", ""), article.get("excerpt", ""), article.get("image", "")]
            for col, value in enumerate(items):
                item = QtWidgets.QTableWidgetItem(value)
                item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
                table.setItem(row, col, item)
        table.setColumnHidden(0, True)
        table.clearSelection()
        self.clear_news_form()

    def load_settings_fields(self):
        settings = self.data.get("settings", {})
        self.settings_fields["siteName"].setText(settings.get("siteName", "ابو صير"))
        self.settings_fields["tagline"].setText(settings.get("tagline", "منصتكم لخدمات القرية"))
        self.settings_fields["primaryColor"].setText(settings.get("primaryColor", self.theme["primary"]))
        self.settings_fields["secondaryColor"].setText(settings.get("secondaryColor", self.theme["accent"]))
        self.settings_fields["accentColor"].setText(settings.get("accentColor", self.theme["surface_alt"]))
        self.settings_fields["textColor"].setText(settings.get("textColor", self.theme["text"]))
        self.settings_fields["heroImage"].setText(settings.get("heroImage", ""))
        self.settings_fields["bannerImage"].setText(settings.get("bannerImage", ""))

    def selected_product_id(self):
        rows = self.product_table.selectionModel().selectedRows()
        if not rows:
            return None
        return self.product_table.item(rows[0].row(), 0).text()

    def selected_doctor_id(self):
        rows = self.doctor_table.selectionModel().selectedRows()
        if not rows:
            return None
        return self.doctor_table.item(rows[0].row(), 0).text()

    def selected_news_id(self):
        rows = self.news_table.selectionModel().selectedRows()
        if not rows:
            return None
        return self.news_table.item(rows[0].row(), 0).text()

    def add_product(self):
        values = {key: field.text().strip() for key, field in self.product_fields.items()}
        if not values["name"]:
            QtWidgets.QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم المنتج")
            return
        record = {**values, "id": f"p{uuid4().hex[:8]}"}
        self.data["products"].append(record)
        self.refresh_products_table()

    def update_product(self):
        record_id = self.selected_product_id()
        if not record_id:
            QtWidgets.QMessageBox.information(self, "تنبيه", "يرجى اختيار منتج")
            return
        values = {key: field.text().strip() for key, field in self.product_fields.items()}
        if not values["name"]:
            QtWidgets.QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم المنتج")
            return
        for product in self.data["products"]:
            if product.get("id") == record_id:
                product.update(values)
                break
        self.refresh_products_table()

    def delete_product(self):
        record_id = self.selected_product_id()
        if not record_id:
            QtWidgets.QMessageBox.information(self, "تنبيه", "يرجى اختيار منتج")
            return
        confirm = QtWidgets.QMessageBox.question(self, "تأكيد", "هل تريد حذف المنتج المحدد؟")
        if confirm != QtWidgets.QMessageBox.StandardButton.Yes:
            return
        self.data["products"] = [item for item in self.data["products"] if item.get("id") != record_id]
        self.refresh_products_table()

    def delete_all_products(self):
        if not self.data["products"]:
            return
        confirm = QtWidgets.QMessageBox.question(self, "تأكيد", "سيتم حذف جميع المنتجات. هل أنت متأكد؟")
        if confirm != QtWidgets.QMessageBox.StandardButton.Yes:
            return
        self.data["products"] = []
        self.refresh_products_table()

    def clear_product_form(self):
        for field in self.product_fields.values():
            field.setText("")

    def on_product_select(self):
        record_id = self.selected_product_id()
        if not record_id:
            return
        for product in self.data["products"]:
            if product.get("id") == record_id:
                for key, field in self.product_fields.items():
                    field.setText(product.get(key, ""))
                break

    def add_doctor(self):
        values = {key: field.text().strip() for key, field in self.doctor_fields.items()}
        if not values["name"]:
            QtWidgets.QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم الطبيب")
            return
        record = {**values, "id": f"d{uuid4().hex[:8]}"}
        self.data["doctors"].append(record)
        self.refresh_doctors_table()

    def update_doctor(self):
        record_id = self.selected_doctor_id()
        if not record_id:
            QtWidgets.QMessageBox.information(self, "تنبيه", "يرجى اختيار طبيب")
            return
        values = {key: field.text().strip() for key, field in self.doctor_fields.items()}
        if not values["name"]:
            QtWidgets.QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم الطبيب")
            return
        for doctor in self.data["doctors"]:
            if doctor.get("id") == record_id:
                doctor.update(values)
                break
        self.refresh_doctors_table()

    def delete_doctor(self):
        record_id = self.selected_doctor_id()
        if not record_id:
            QtWidgets.QMessageBox.information(self, "تنبيه", "يرجى اختيار طبيب")
            return
        confirm = QtWidgets.QMessageBox.question(self, "تأكيد", "هل تريد حذف الطبيب المحدد؟")
        if confirm != QtWidgets.QMessageBox.StandardButton.Yes:
            return
        self.data["doctors"] = [item for item in self.data["doctors"] if item.get("id") != record_id]
        self.refresh_doctors_table()

    def delete_all_doctors(self):
        if not self.data["doctors"]:
            return
        confirm = QtWidgets.QMessageBox.question(self, "تأكيد", "سيتم حذف جميع الأطباء. هل أنت متأكد؟")
        if confirm != QtWidgets.QMessageBox.StandardButton.Yes:
            return
        self.data["doctors"] = []
        self.refresh_doctors_table()

    def clear_doctor_form(self):
        for field in self.doctor_fields.values():
            field.setText("")

    def on_doctor_select(self):
        record_id = self.selected_doctor_id()
        if not record_id:
            return
        for doctor in self.data["doctors"]:
            if doctor.get("id") == record_id:
                for key, field in self.doctor_fields.items():
                    field.setText(doctor.get(key, ""))
                break

    def add_news(self):
        title = self.news_fields["title"].text().strip()
        category = self.news_fields["category"].currentText()
        image = self.news_fields["image"].text().strip()
        excerpt = self.news_excerpt.toPlainText().strip()
        content = self.news_content.toPlainText().strip()
        if not title:
            QtWidgets.QMessageBox.warning(self, "تنبيه", "يرجى إدخال عنوان الخبر")
            return
        record = {
            "id": f"n{uuid4().hex[:8]}",
            "title": title,
            "category": category,
            "excerpt": excerpt,
            "content": content,
            "image": image
        }
        self.data["news"].append(record)
        self.refresh_news_table()

    def update_news(self):
        record_id = self.selected_news_id()
        if not record_id:
            QtWidgets.QMessageBox.information(self, "تنبيه", "يرجى اختيار خبر")
            return
        title = self.news_fields["title"].text().strip()
        if not title:
            QtWidgets.QMessageBox.warning(self, "تنبيه", "يرجى إدخال عنوان الخبر")
            return
        for news in self.data["news"]:
            if news.get("id") == record_id:
                news.update({
                    "title": title,
                    "category": self.news_fields["category"].currentText(),
                    "excerpt": self.news_excerpt.toPlainText().strip(),
                    "content": self.news_content.toPlainText().strip(),
                    "image": self.news_fields["image"].text().strip()
                })
                break
        self.refresh_news_table()

    def delete_news(self):
        record_id = self.selected_news_id()
        if not record_id:
            QtWidgets.QMessageBox.information(self, "تنبيه", "يرجى اختيار خبر")
            return
        confirm = QtWidgets.QMessageBox.question(self, "تأكيد", "هل تريد حذف الخبر المحدد؟")
        if confirm != QtWidgets.QMessageBox.StandardButton.Yes:
            return
        self.data["news"] = [item for item in self.data["news"] if item.get("id") != record_id]
        self.refresh_news_table()

    def delete_all_news(self):
        if not self.data["news"]:
            return
        confirm = QtWidgets.QMessageBox.question(self, "تأكيد", "سيتم حذف جميع الأخبار. هل أنت متأكد؟")
        if confirm != QtWidgets.QMessageBox.StandardButton.Yes:
            return
        self.data["news"] = []
        self.refresh_news_table()

    def clear_news_form(self):
        self.news_fields["title"].setText("")
        self.news_fields["category"].setCurrentIndex(0)
        self.news_fields["image"].setText("")
        self.news_excerpt.setPlainText("")
        self.news_content.setPlainText("")

    def on_news_select(self):
        record_id = self.selected_news_id()
        if not record_id:
            return
        for news in self.data["news"]:
            if news.get("id") == record_id:
                self.news_fields["title"].setText(news.get("title", ""))
                idx = self.news_fields["category"].findText(news.get("category", "أخبار عامة"))
                self.news_fields["category"].setCurrentIndex(max(idx, 0))
                self.news_fields["image"].setText(news.get("image", ""))
                self.news_excerpt.setPlainText(news.get("excerpt", ""))
                self.news_content.setPlainText(news.get("content", ""))
                break

    def save_settings(self):
        for key, field in self.settings_fields.items():
            self.data.setdefault("settings", {})[key] = field.text().strip()
        self.save_and_notify()
        
        # تحديث config.json عبر API
        self.update_config_via_api()
    
    def update_config_via_api(self):
        """تحديث config.json عبر API من السيرفر"""
        try:
            # قراءة الإعدادات الحالية من البرنامج
            settings = self.data.get("settings", {})
            
            # إعداد البيانات المراد إرسالها
            config_update = {
                "app": {
                    "name": settings.get("siteName", "بلدنا - Baladna"),
                    "description": settings.get("tagline", "منصة خدمات القرية والخدمات المحلية")
                }
            }
            
            # إرسال الطلب إلى السيرفر
            import json as json_module
            config_json = json_module.dumps(config_update, ensure_ascii=False).encode('utf-8')
            
            request = urllib.request.Request(
                f"{API_URL}/config",
                data=config_json,
                headers={'Content-Type': 'application/json'},
                method='PUT'
            )
            
            try:
                with urllib.request.urlopen(request) as response:
                    result = json_module.loads(response.read().decode('utf-8'))
                    print(f"✅ تم تحديث الإعدادات على السيرفر: {result.get('message', 'تم بنجاح')}")
            except urllib.error.URLError as e:
                print(f"⚠️ تعذر الاتصال بالسيرفر: {e}")
                print("🔄 تم حفظ الإعدادات محليًا فقط")
            
        except Exception as e:
            print(f"❌ خطأ في تحديث الإعدادات على السيرفر: {e}")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    
    # تحميل خطوط Cairo
    font_path = Path(__file__).with_name("Cairo-Bold.ttf")
    if font_path.exists():
        font_id = QtGui.QFontDatabase.addApplicationFont(str(font_path))
        if font_id >= 0:
            font_families = QtGui.QFontDatabase.applicationFontFamilies(font_id)
            if font_families:
                app.setFont(QtGui.QFont(font_families[0], 8))
        else:
            app.setFont(QtGui.QFont("Cairo-Bold", 8))
    else:
        app.setFont(QtGui.QFont("Cairo-Bold", 8))
    
    # عرض نافذة تسجيل الدخول أولاً
    login_window = LoginWindow()
    if login_window.exec() == QtWidgets.QDialog.DialogCode.Accepted:
        # إذا نجح التسجيل، عرض النافذة الرئيسية
        window = AbuSirManager()
        window.center_on_screen()
        window.show()
        sys.exit(app.exec())
    else:
        # إذا تم الإغلاق، إغلاق التطبيق
        sys.exit(0)
