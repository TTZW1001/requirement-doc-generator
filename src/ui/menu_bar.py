from PyQt5.QtWidgets import (
    QMenuBar, QMenu, QAction, QDialog, QVBoxLayout, 
    QLabel, QLineEdit, QDialogButtonBox, QMessageBox, QActionGroup
)
from core.config_manager import ConfigManager

class ApiKeyDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("API 设置")
        self.config = ConfigManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("DeepSeek API Key:"))
        self.key_input = QLineEdit()
        self.key_input.setEchoMode(QLineEdit.Password)
        self.key_input.setText(self.config.get_api_key())
        layout.addWidget(self.key_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.save_key)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def save_key(self):
        key = self.key_input.text().strip()
        self.config.set_api_key(key)
        self.accept()

class MenuBar(QMenuBar):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.config = ConfigManager()
        self.init_ui()

    def init_ui(self):
        # File Menu
        file_menu = self.addMenu("文件")
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.parent.close)
        file_menu.addAction(exit_action)
        
        # Settings Menu
        settings_menu = self.addMenu("设置")
        api_action = QAction("API 配置", self)
        api_action.triggered.connect(self.show_api_dialog)
        settings_menu.addAction(api_action)
        
        hist_action = QAction("历史记录", self)
        hist_action.triggered.connect(self.parent.show_history_dialog)
        settings_menu.addAction(hist_action)

        # Theme Menu
        theme_menu = settings_menu.addMenu("主题切换")
        self.theme_group = QActionGroup(self)
        
        self.light_action = QAction("日间模式", self)
        self.light_action.setCheckable(True)
        self.light_action.triggered.connect(lambda: self.parent.switch_theme("Light"))
        theme_menu.addAction(self.light_action)
        self.theme_group.addAction(self.light_action)
        
        self.dark_action = QAction("夜间模式", self)
        self.dark_action.setCheckable(True)
        self.dark_action.triggered.connect(lambda: self.parent.switch_theme("Dark"))
        theme_menu.addAction(self.dark_action)
        self.theme_group.addAction(self.dark_action)

        # Font Size Menu
        font_menu = settings_menu.addMenu("字体大小")
        self.font_group = QActionGroup(self)
        
        self.font_actions = {}
        for size, label in [(14, "标准"), (16, "中等"), (18, "大号"), (20, "特大")]:
            action = QAction(f"{label} ({size}px)", self)
            action.setCheckable(True)
            action.triggered.connect(lambda checked, s=size: self.parent.switch_font_size(s))
            font_menu.addAction(action)
            self.font_group.addAction(action)
            self.font_actions[size] = action
            
        # Initialize check states
        self.init_check_states()
        
        # Help Menu
        help_menu = self.addMenu("帮助")
        about_action = QAction("关于", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def init_check_states(self):
        # Set Theme Check
        current_theme = self.config.get_theme_mode()
        if current_theme == "Dark":
            self.dark_action.setChecked(True)
        else:
            self.light_action.setChecked(True)
            
        # Set Font Check
        current_font = self.config.get_font_size()
        # Find closest match or default
        if current_font in self.font_actions:
            self.font_actions[current_font].setChecked(True)
        else:
            self.font_actions[16].setChecked(True) # Default fallback

    def show_api_dialog(self):
        dialog = ApiKeyDialog(self)
        if dialog.exec_():
            QMessageBox.information(self, "提示", "API Key 已保存")

    def show_about(self):
        QMessageBox.about(self, "关于",
                          "AI编程助手 — 需求文档生成器\n版本: 1.0\n\n制作人：小贴\n\n基于 DeepSeek API 自动生成项目需求文档。")


