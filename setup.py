import sys
from cx_Freeze import setup, Executable

# Dependencies
build_exe_options = {
    "packages": ["os", "sys", "PyQt5.QtCore", "PyQt5.QtGui", "PyQt5.QtWidgets", "markdown", "sqlite3", "openai"],
    "include_files": [
        ("resources", "resources"),
        ("src/ui", "ui"),
        ("src/core", "core"),
        ("src/data", "data"),
        ("src/utils", "utils")
    ],
    "excludes": ["tkinter", "unittest"]
}

# GUI applications require a different base on Windows
base = None
if sys.platform == "win32":
    base = "Win32GUI"

setup(
    name="AI需求文档生成器",
    version="1.0",
    description="基于DeepSeek API的需求文档生成器",
    options={"build_exe": build_exe_options},
    executables=[Executable("src/main.py", base=base, target_name="AI需求文档生成器.exe", icon="resources/icons/app_icon.ico")]
)

