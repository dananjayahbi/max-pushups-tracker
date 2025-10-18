"""
Configuration settings for Pushup Tracker
"""

# Application settings
APP_NAME = "Pushup Tracker"
APP_VERSION = "1.0.0"
DEFAULT_GOAL = 100

# Database settings
DB_NAME = "pushups.db"

# UI settings
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 650
AUTO_REFRESH_INTERVAL = 5000  # milliseconds

# Color scheme
COLORS = {
    'bg': '#f0f0f0',
    'frame_bg': '#ffffff',
    'accent': '#0078d4',
    'success': '#28a745',
    'text': '#000000',
    'error': '#dc3545'
}

# Quick add buttons
QUICK_ADD_VALUES = [10, 25, 50]

# Records display
MAX_RECENT_RECORDS = 20
