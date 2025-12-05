import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from core.parser import ChatParser
    print("Import successful")
except ImportError as e:
    print(f"Import failed: {e}")
    sys.exit(1)

print("Test finished")
