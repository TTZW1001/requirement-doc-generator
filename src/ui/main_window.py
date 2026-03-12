from PyQt5.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter
from PyQt5.QtCore import Qt
import os

from ui.left_panel import LeftPanel
from ui.right_panel import RightPanel
from ui.menu_bar import MenuBar
from ui.history_dialog import HistoryDialog
from core.document_generator import DocumentGenerator
from data.database import DatabaseManager

from core.config_manager import ConfigManager
from PyQt5.QtCore import QFile, QTextStream

from PyQt5.QtGui import QIcon
from utils.helpers import get_resource_path

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI编程助手 — 需求文档生成器")
        self.resize(1920, 1200)
        # Update path to reflect new location: resources/icons/app_icon.png
        self.setWindowIcon(QIcon(get_resource_path(os.path.join("resources", "icons", "app_icon.png"))))
        
        self.doc_generator = DocumentGenerator()
        self.db = DatabaseManager()
        self.config = ConfigManager()
        
        self.init_ui()
        self.load_theme(self.config.get_theme_mode())
        self.apply_font_size(self.config.get_font_size())
        
    def init_ui(self):
        # Menu Bar
        self.setMenuBar(MenuBar(self))
        
        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main Layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Splitter
        splitter = QSplitter(Qt.Horizontal)
        
        # Panels
        self.left_panel = LeftPanel(self.doc_generator)
        self.right_panel = RightPanel()
        
        splitter.addWidget(self.left_panel)
        splitter.addWidget(self.right_panel)
        splitter.setStretchFactor(1, 1) # Right panel takes more space
        
        main_layout.addWidget(splitter)

        # Connect signals
        self.left_panel.generate_signal.connect(self.handle_generation)
        self.left_panel.recommend_signal.connect(self.handle_recommendation)

    def handle_generation(self, data):
        # Update Right Panel
        self.right_panel.set_content(data['content'])
        
        # Save to History
        self.db.add_history(
            data['project_name'],
            data['description'],
            data['tech_stack'],
            data['style'],
            data['content']
        )
        # Note: detailed_requirements is not currently saved in history DB structure, 
        # but could be added if schema is updated. For now, it's just used for generation.

    def handle_recommendation(self, data):
        # Currently handled within LeftPanel, but can be extended here
        pass

    def show_history_dialog(self):
        dialog = HistoryDialog(self)
        if dialog.exec_():
            # Restore configuration if accepted
            if dialog.selected_history:
                self.restore_history(dialog.selected_history)

    def restore_history(self, history_data):
        self.left_panel.set_data(history_data)
        self.right_panel.set_content(history_data['content'])

    def load_theme(self, mode):
        qss_file_name = "light.qss" if mode == "Light" else "dark.qss"
        # Ensure path uses forward slashes for Qt style sheets or proper os separators
        qss_path = get_resource_path(os.path.join("resources", "styles", qss_file_name))
        
        file = QFile(qss_path)
        if file.open(QFile.ReadOnly | QFile.Text):
            stream = QTextStream(file)
            self.current_style = stream.readAll()
            self.setStyleSheet(self.current_style)
            file.close()
            # Re-apply font size after theme change as theme might reset it
            self.apply_font_size(self.config.get_font_size())
        else:
            print(f"Failed to load theme: {qss_path}")

    def switch_theme(self, mode):
        self.config.set_theme_mode(mode)
        self.load_theme(mode)

    def apply_font_size(self, size):
        # We append a global font rule to the current stylesheet
        # This is a bit hacky but works for global override
        font_style = f"""
        QWidget {{ font-size: {size}px; }}
        QGroupBox {{ font-size: {size+2}px; }}
        """
        # We need to reload the base theme first to avoid appending multiple times
        base_theme_mode = self.config.get_theme_mode()
        qss_file_name = "light.qss" if base_theme_mode == "Light" else "dark.qss"
        qss_path = get_resource_path(os.path.join("resources", "styles", qss_file_name))
        
        file = QFile(qss_path)
        if file.open(QFile.ReadOnly | QFile.Text):
            stream = QTextStream(file)
            base_style = stream.readAll()
            file.close()
            self.setStyleSheet(base_style + font_style)

    def switch_font_size(self, size):
        self.config.set_font_size(size)
        self.apply_font_size(size)
