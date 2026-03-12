from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QTextBrowser, 
    QPushButton, QSplitter, QFileDialog, QMessageBox
)
from PyQt5.QtCore import Qt
import markdown

class RightPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Toolbar
        toolbar = QHBoxLayout()
        self.export_btn = QPushButton("导出文档")
        self.export_btn.clicked.connect(self.export_document)
        self.copy_btn = QPushButton("复制到剪贴板")
        self.copy_btn.clicked.connect(self.copy_to_clipboard)
        
        toolbar.addWidget(self.export_btn)
        toolbar.addWidget(self.copy_btn)
        toolbar.addStretch()
        
        layout.addLayout(toolbar)
        
        # Splitter for Editor and Preview
        splitter = QSplitter(Qt.Horizontal)
        
        self.editor = QTextEdit()
        self.editor.setPlaceholderText("生成的 Markdown 文档将显示在这里，您可以进行编辑...")
        self.editor.textChanged.connect(self.update_preview)
        
        self.preview = QTextBrowser()
        self.preview.setOpenExternalLinks(True)
        
        splitter.addWidget(self.editor)
        splitter.addWidget(self.preview)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter)

    def set_content(self, content):
        self.editor.setPlainText(content)

    def update_preview(self):
        text = self.editor.toPlainText()
        html = markdown.markdown(text, extensions=['fenced_code', 'tables'])
        # Add basic CSS for better look
        css = """
        <style>
            body { font-family: sans-serif; padding: 10px; }
            h1, h2, h3 { color: #333; }
            code { background-color: #f0f0f0; padding: 2px 4px; border-radius: 4px; }
            pre { background-color: #f0f0f0; padding: 10px; border-radius: 4px; }
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid #ddd; padding: 8px; }
            th { background-color: #f2f2f2; }
        </style>
        """
        self.preview.setHtml(css + html)

    def export_document(self):
        content = self.editor.toPlainText()
        if not content:
            QMessageBox.warning(self, "警告", "没有内容可导出")
            return
            
        file_path, _ = QFileDialog.getSaveFileName(self, "导出 Markdown", "", "Markdown Files (*.md);;All Files (*)")
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                QMessageBox.information(self, "成功", "文档已导出")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")

    def copy_to_clipboard(self):
        self.editor.selectAll()
        self.editor.copy()
        text_cursor = self.editor.textCursor()
        text_cursor.clearSelection()
        self.editor.setTextCursor(text_cursor)
        QMessageBox.information(self, "成功", "已复制到剪贴板")

