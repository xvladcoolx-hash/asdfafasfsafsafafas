import json
import os
from config.settings import DATA_DIR

class TemplateManager:
    def __init__(self):
        self.file_path = os.path.join(DATA_DIR, 'templates.json')
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump({}, f, ensure_ascii=False, indent=4)

    def load_templates(self):
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_template(self, name, messages):
        templates = self.load_templates()
        templates[name] = messages
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(templates, f, ensure_ascii=False, indent=4)
        return True

    def delete_template(self, name):
        templates = self.load_templates()
        if name in templates:
            del templates[name]
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(templates, f, ensure_ascii=False, indent=4)
            return True
        return False

    def get_template(self, name):
        templates = self.load_templates()
        return templates.get(name)
