from data.database import DatabaseManager

class ConfigManager:
    def __init__(self):
        self.db = DatabaseManager()

    def get_api_key(self):
        return self.db.get_config("api_key", "")

    def set_api_key(self, key):
        self.db.set_config("api_key", key)

    def get_theme_mode(self):
        return self.db.get_config("theme_mode", "Light")

    def set_theme_mode(self, mode):
        self.db.set_config("theme_mode", mode)
        
    def get_font_size(self):
        return int(self.db.get_config("font_size", "16"))
        
    def set_font_size(self, size):
        self.db.set_config("font_size", str(size))

