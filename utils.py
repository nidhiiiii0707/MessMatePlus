import pandas as pd
from datetime import datetime

def format_timestamp(timestamp):
    """Format timestamp for display"""
    return timestamp.strftime("%Y-%m-%d %H:%M")

def get_rating_color(rating):
    """Get color based on rating"""
    if rating >= 4:
        return "green"
    elif rating >= 3:
        return "orange"
    else:
        return "red"

# Test functions
if __name__ == "__main__":
    print("Utils module loaded successfully")