import json
from core.ai_client import AIClient
from core.config_manager import ConfigManager

class DocumentGenerator:
    def __init__(self):
        self.config_manager = ConfigManager()
        self.ai_client = None
        self._refresh_client()

    def _refresh_client(self):
        api_key = self.config_manager.get_api_key()
        self.ai_client = AIClient(api_key)

    def get_recommendations(self, project_name, description, style):
        self._refresh_client() # Ensure key is up to date
        try:
            result_json = self.ai_client.analyze_requirements(project_name, description, style)
            # Try to parse JSON from response (handling potential markdown code blocks)
            cleaned_json = result_json.replace('```json', '').replace('```', '').strip()
            return json.loads(cleaned_json)
        except Exception as e:
            return {
                "error": str(e)
            }

    def analyze_detailed_requirements(self, project_name, description, style):
        self._refresh_client()
        return self.ai_client.analyze_detailed_requirements(project_name, description, style)

    def generate_full_doc(self, project_name, description, tech_stack, style, detailed_req=""):
        self._refresh_client()
        return self.ai_client.generate_document(project_name, description, tech_stack, style, detailed_req)

