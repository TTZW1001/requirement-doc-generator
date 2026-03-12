import sys
import os

def get_resource_path(relative_path):
    """ Get absolute path to resource, works for dev, PyInstaller and Nuitka """
    if getattr(sys, 'frozen', False):
        # PyInstaller stores path in _MEIPASS
        if hasattr(sys, '_MEIPASS'):
            base_path = sys._MEIPASS
        # Nuitka / cx_Freeze puts resources next to executable or in embedded dir
        else:
            # For Nuitka standalone, resources are usually next to the exe or in the package dir
            # If we package resources inside src, they might be in src/resources relative to exe
            base_path = os.path.dirname(sys.executable)
    else:
        # In dev, we are in src/utils/, so project root is ../.. -> src is ..
        # Now resources are in src/resources, so we go up one level from utils to src
        base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    return os.path.join(base_path, relative_path)
