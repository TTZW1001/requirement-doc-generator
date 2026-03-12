from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QListWidgetItem, 
    QPushButton, QHBoxLayout, QTextBrowser, QSplitter,
    QMessageBox
)
from PyQt5.QtCore import Qt
from data.database import DatabaseManager

class HistoryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("历史记录")
        self.resize(800, 600)
        self.db = DatabaseManager()
        self.selected_history = None
        self.init_ui()
        self.load_history()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        splitter = QSplitter(Qt.Horizontal)
        
        # List
        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self.show_details)
        splitter.addWidget(self.list_widget)
        
        # Details
        self.details_view = QTextBrowser()
        splitter.addWidget(self.details_view)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        layout.addWidget(splitter)
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.restore_btn = QPushButton("恢复此配置")
        self.restore_btn.clicked.connect(self.accept_restore)
        self.restore_btn.setEnabled(False)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(self.restore_btn)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

    def load_history(self):
        history = self.db.get_history()
        for item in history:
            title = f"{item['timestamp']} - {item['project_name']}"
            list_item = QListWidgetItem(title)
            list_item.setData(Qt.UserRole, item)
            self.list_widget.addItem(list_item)

    def show_details(self, item):
        data = item.data(Qt.UserRole)
        self.selected_history = data
        
        details = f"""
        <h2>{data['project_name']}</h2>
        <p><b>时间:</b> {data['timestamp']}</p>
        <p><b>风格:</b> {data['style']}</p>
        <p><b>技术栈:</b> {data['tech_stack']}</p>
        <hr>
        <p><b>描述:</b></p>
        <p>{data['description']}</p>
        """
        self.details_view.setHtml(details)
        self.restore_btn.setEnabled(True)

    def accept_restore(self):
        if self.selected_history:
            self.accept()

