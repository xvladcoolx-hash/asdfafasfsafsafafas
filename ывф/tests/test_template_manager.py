import os
import json
import unittest
import sys
import traceback

try:
    from core.template_manager import TemplateManager
    from config.settings import DATA_DIR
except ImportError as e:
    print(f"IMPORT ERROR: {e}")
    traceback.print_exc()
    sys.exit(1)

class TestTemplateManager(unittest.TestCase):
    def setUp(self):
        # Use a temp file for testing
        self.manager = TemplateManager()
        self.manager.file_path = os.path.join(DATA_DIR, 'test_templates.json')
        if os.path.exists(self.manager.file_path):
            os.remove(self.manager.file_path)
        self.manager._ensure_file()

    def tearDown(self):
        if os.path.exists(self.manager.file_path):
            os.remove(self.manager.file_path)

    def test_save_and_load(self):
        print("\nTesting Save and Load...")
        self.manager.save_template("Test1", ["Msg1", "Msg2"])
        templates = self.manager.load_templates()
        self.assertIn("Test1", templates)
        self.assertEqual(templates["Test1"], ["Msg1", "Msg2"])
        print("✅ Save and Load passed")

    def test_delete(self):
        print("\nTesting Delete...")
        self.manager.save_template("Test2", ["Msg"])
        self.manager.delete_template("Test2")
        templates = self.manager.load_templates()
        self.assertNotIn("Test2", templates)
        print("✅ Delete passed")

if __name__ == '__main__':
    try:
        unittest.main()
    except Exception as e:
        print(f"RUNTIME ERROR: {e}")
        traceback.print_exc()
