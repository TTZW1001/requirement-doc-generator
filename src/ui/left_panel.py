from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QTextEdit, 
    QGroupBox, QCheckBox, QPushButton, QComboBox, QFormLayout, 
    QScrollArea, QHBoxLayout, QMessageBox, QProgressBar
)
from PyQt5.QtCore import Qt, pyqtSignal, QThread

class WorkerThread(QThread):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)

    def __init__(self, target, *args, **kwargs):
        super().__init__()
        self.target = target
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            result = self.target(*self.args, **self.kwargs)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))

class LeftPanel(QWidget):
    generate_signal = pyqtSignal(dict) # Emits dict with content and metadata
    recommend_signal = pyqtSignal(dict) # Emits recommendations
    detailed_req_signal = pyqtSignal(str) # Emits detailed requirements

    def __init__(self, doc_generator):
        super().__init__()
        self.doc_generator = doc_generator
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Scroll Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content_widget = QWidget()
        scroll_layout = QVBoxLayout(content_widget)
        
        # 1. Basic Info
        info_group = QGroupBox("项目基本信息")
        info_layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(100)
        self.desc_input.textChanged.connect(self.update_char_count)
        
        self.char_count_label = QLabel("0 字符")
        self.char_count_label.setAlignment(Qt.AlignRight)
        
        info_layout.addRow("项目名称:", self.name_input)
        info_layout.addRow("项目描述:", self.desc_input)
        info_layout.addRow("", self.char_count_label)
        
        info_group.setLayout(info_layout)
        scroll_layout.addWidget(info_group)
        
        # 2. Style
        style_group = QGroupBox("界面风格")
        style_layout = QVBoxLayout()
        self.style_combo = QComboBox()
        self.style_combo.addItems(["简约", "现代", "商务", "科技感", "卡通", "自定义"])
        style_layout.addWidget(self.style_combo)
        style_group.setLayout(style_layout)
        scroll_layout.addWidget(style_group)

        # 3. Tech Stack
        tech_group = QGroupBox("技术栈 (AI 推荐)")
        tech_layout = QVBoxLayout()
        
        self.recommend_btn = QPushButton("获取 AI 推荐")
        self.recommend_btn.clicked.connect(self.start_recommendation)
        tech_layout.addWidget(self.recommend_btn)
        
        self.tech_display = QTextEdit()
        self.tech_display.setReadOnly(False) # Allow editing
        self.tech_display.setPlaceholderText("技术栈将显示在这里，也可手动输入...")
        self.tech_display.setMaximumHeight(100)
        tech_layout.addWidget(self.tech_display)
        
        tech_group.setLayout(tech_layout)
        scroll_layout.addWidget(tech_group)

        # 4. Detailed Requirements (New)
        req_group = QGroupBox("详细需求 (AI 分析/手动编辑)")
        req_layout = QVBoxLayout()
        
        self.req_btn = QPushButton("生成详细需求列表")
        self.req_btn.clicked.connect(self.start_detailed_analysis)
        req_layout.addWidget(self.req_btn)
        
        self.req_display = QTextEdit()
        self.req_display.setPlaceholderText("在此处列出详细功能点，AI 将基于此生成文档...")
        self.req_display.setMinimumHeight(150)
        req_layout.addWidget(self.req_display)
        
        req_group.setLayout(req_layout)
        scroll_layout.addWidget(req_group)
        
        scroll.setWidget(content_widget)
        layout.addWidget(scroll)
        
        # 5. Control Buttons
        btn_layout = QHBoxLayout()
        self.gen_btn = QPushButton("生成需求文档")
        self.gen_btn.clicked.connect(self.start_generation)
        self.gen_btn.setStyleSheet("background-color: #007bff; color: white; font-weight: bold; padding: 10px;")
        
        self.reset_btn = QPushButton("重置")
        self.reset_btn.clicked.connect(self.reset_form)
        
        btn_layout.addWidget(self.gen_btn)
        btn_layout.addWidget(self.reset_btn)
        layout.addLayout(btn_layout)

        # Progress Bar
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

    def update_char_count(self):
        text = self.desc_input.toPlainText()
        self.char_count_label.setText(f"{len(text)} 字符")

    def reset_form(self):
        self.name_input.clear()
        self.desc_input.clear()
        self.tech_display.clear()
        self.style_combo.setCurrentIndex(0)

    def start_recommendation(self):
        name = self.name_input.text()
        desc = self.desc_input.toPlainText()
        style = self.style_combo.currentText()
        
        if not desc:
            QMessageBox.warning(self, "提示", "请先输入项目描述")
            return

        self.progress.setVisible(True)
        self.progress.setRange(0, 0) # Indeterminate
        self.recommend_btn.setEnabled(False)
        
        self.thread = WorkerThread(self.doc_generator.get_recommendations, name, desc, style)
        self.thread.finished.connect(self.on_recommendation_done)
        self.thread.error.connect(self.on_error)
        self.thread.start()

    def on_recommendation_done(self, result):
        self.progress.setVisible(False)
        self.recommend_btn.setEnabled(True)
        
        if "error" in result:
            QMessageBox.critical(self, "错误", result["error"])
        else:
            stack = result.get("recommended_stack", {})
            text = f"Frontend: {stack.get('frontend', 'N/A')}\n" \
                   f"Backend: {stack.get('backend', 'N/A')}\n" \
                   f"Database: {stack.get('database', 'N/A')}\n" \
                   f"Others: {stack.get('others', 'N/A')}"
            self.tech_display.setPlainText(text)
            QMessageBox.information(self, "推荐完成", "AI 已根据描述推荐技术栈")

    def start_detailed_analysis(self):
        name = self.name_input.text()
        desc = self.desc_input.toPlainText()
        style = self.style_combo.currentText()
        
        if not desc:
            QMessageBox.warning(self, "提示", "请先输入项目描述")
            return

        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.req_btn.setEnabled(False)
        
        # We reuse the same AI client method or create a new one. 
        # For simplicity, we'll add a method to doc_generator
        self.thread = WorkerThread(self.doc_generator.analyze_detailed_requirements, name, desc, style)
        self.thread.finished.connect(self.on_detailed_analysis_done)
        self.thread.error.connect(self.on_error)
        self.thread.start()

    def on_detailed_analysis_done(self, result):
        self.progress.setVisible(False)
        self.req_btn.setEnabled(True)
        self.req_display.setPlainText(result)
        QMessageBox.information(self, "完成", "AI 已生成详细需求列表，请核对修改")

    def start_generation(self):
        name = self.name_input.text()
        desc = self.desc_input.toPlainText()
        stack = self.tech_display.toPlainText()
        style = self.style_combo.currentText()
        detailed_req = self.req_display.toPlainText()
        
        if not name or not desc:
            QMessageBox.warning(self, "提示", "请填写项目名称和描述")
            return
            
        self.current_generating_inputs = {
            "project_name": name,
            "description": desc,
            "tech_stack": stack,
            "style": style,
            "detailed_requirements": detailed_req
        }

        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.gen_btn.setEnabled(False)
        
        self.thread = WorkerThread(self.doc_generator.generate_full_doc, name, desc, stack, style, detailed_req)
        self.thread.finished.connect(self.on_generation_done)
        self.thread.error.connect(self.on_error)
        self.thread.start()

    def on_generation_done(self, markdown_content):
        self.progress.setVisible(False)
        self.gen_btn.setEnabled(True)
        
        result_data = {
            "content": markdown_content,
            **self.current_generating_inputs
        }
        self.generate_signal.emit(result_data)

    def set_data(self, data):
        self.name_input.setText(data.get('project_name', ''))
        self.desc_input.setPlainText(data.get('description', ''))
        self.tech_display.setPlainText(data.get('tech_stack', ''))
        self.req_display.setPlainText(data.get('detailed_requirements', '')) # Restore detailed req
        index = self.style_combo.findText(data.get('style', ''))
        if index >= 0:
            self.style_combo.setCurrentIndex(index)
            
    def on_error(self, error_msg):
        self.progress.setVisible(False)
        self.recommend_btn.setEnabled(True)
        self.req_btn.setEnabled(True)
        self.gen_btn.setEnabled(True)
        QMessageBox.critical(self, "错误", error_msg)

