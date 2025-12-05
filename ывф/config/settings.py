import os

# API Credentials (можно вынести в env переменные)
API_ID = 2040
API_HASH = 'b18441a1ff607e10a989891a5462e627'

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SESSIONS_DIR = os.path.join(BASE_DIR, 'sessions')
DATA_DIR = os.path.join(BASE_DIR, 'data')

# Default Delays
DEFAULT_DELAYS = {
    'between_messages': "5",
    'between_users': "15",
    'spam_check_interval': 7,
    'typing_duration': "1-2"
}

# Admin Password (fixed)
ADMIN_PASSWORD = "admin123"

# Ensure directories exist
os.makedirs(SESSIONS_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)
