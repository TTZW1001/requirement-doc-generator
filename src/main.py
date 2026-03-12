import sys
import os
import traceback

# Add project root to path
# When frozen, base path is distinct
if getattr(sys, 'frozen', False):
    base_path = sys._MEIPASS
    # Adjust path to find src modules if they are bundled
    # But usually PyInstaller handles imports if --paths is correct
    # Let's try to add the current directory to sys.path just in case
    sys.path.append(os.path.dirname(sys.executable))
else:
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtGui import QIcon
# Wrap imports in try-except to catch import errors early
try:
    from ui.main_window import MainWindow
    from utils.helpers import get_resource_path
except ImportError as e:
    # Use ctypes for a raw message box if PyQt fails or imports fail
    import ctypes
    ctypes.windll.user32.MessageBoxW(0, f"Import Error: {str(e)}\nPath: {sys.path}", "Error", 0)
    sys.exit(1)

def main():
    try:
        app = QApplication(sys.argv)
        
        icon_path = get_resource_path("resources/icons/app_icon.png")
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
        
        window = MainWindow()
        window.show()
        
        sys.exit(app.exec_())
    except Exception as e:
        error_msg = f"Crash Error:\n{str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        # Try to use QMessageBox
        try:
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Critical)
            msg.setText("Application Crashed")
            msg.setInformativeText(error_msg)
            msg.setWindowTitle("Error")
            msg.exec_()
        except:
            # Fallback to file logging if GUI fails completely
            with open("crash_log.txt", "w") as f:
                f.write(error_msg)
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, "Application crashed. See crash_log.txt", "Critical Error", 0)

if __name__ == "__main__":
    main()

