import sqlite3
import pandas as pd
from datetime import datetime

def init_db():
    """
    Initialize the database and create tables if they don't exist
    """
    conn = sqlite3.connect('mess_feedback.db')
    c = conn.cursor()
    
    # Create feedback table
    c.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rating INTEGER,
            comment TEXT,
            photo BLOB,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            anonymous BOOLEAN DEFAULT FALSE,
            sentiment TEXT,
            sentiment_score REAL
        )
    ''')
    
    # Create alerts table for tracking generated alerts
    c.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feedback_id INTEGER,
            alert_type TEXT,
            alert_message TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            resolved BOOLEAN DEFAULT FALSE,
            FOREIGN KEY (feedback_id) REFERENCES feedback (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")

def add_feedback(rating, comment, photo=None, anonymous=False, sentiment=None, sentiment_score=None):
    """
    Add new feedback to the database
    """
    conn = sqlite3.connect('mess_feedback.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO feedback (rating, comment, photo, anonymous, sentiment, sentiment_score)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (rating, comment, photo, anonymous, sentiment, sentiment_score))
    conn.commit()
    feedback_id = c.lastrowid
    conn.close()
    print(f"✅ Feedback added with ID: {feedback_id}")
    return feedback_id

def get_all_feedback():
    """
    Retrieve all feedback from database
    """
    conn = sqlite3.connect('mess_feedback.db')
    c = conn.cursor()
    c.execute('''
        SELECT id, rating, comment, timestamp, anonymous, sentiment, sentiment_score 
        FROM feedback 
        ORDER BY timestamp DESC
    ''')
    data = c.fetchall()
    conn.close()
    return data

def get_feedback_as_dataframe():
    """
    Get all feedback as pandas DataFrame for analysis
    """
    conn = sqlite3.connect('mess_feedback.db')
    df = pd.read_sql_query('''
        SELECT id, rating, comment, timestamp, anonymous, sentiment, sentiment_score 
        FROM feedback 
        ORDER BY timestamp DESC
    ''', conn)
    conn.close()
    return df

def get_recent_feedback(limit=10):
    """
    Get recent feedback entries
    """
    conn = sqlite3.connect('mess_feedback.db')
    c = conn.cursor()
    c.execute('''
        SELECT id, rating, comment, timestamp, anonymous, sentiment, sentiment_score 
        FROM feedback 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (limit,))
    data = c.fetchall()
    conn.close()
    return data

def get_feedback_stats():
    """
    Get basic statistics about feedback
    """
    conn = sqlite3.connect('mess_feedback.db')
    c = conn.cursor()
    
    # Average rating
    c.execute('SELECT AVG(rating) FROM feedback')
    avg_rating = c.fetchone()[0] or 0
    
    # Total feedback count
    c.execute('SELECT COUNT(*) FROM feedback')
    total_feedback = c.fetchone()[0]
    
    # Sentiment distribution
    c.execute('SELECT sentiment, COUNT(*) FROM feedback WHERE sentiment IS NOT NULL GROUP BY sentiment')
    sentiment_dist = dict(c.fetchall())
    
    conn.close()
    
    return {
        'avg_rating': round(avg_rating, 2),
        'total_feedback': total_feedback,
        'sentiment_dist': sentiment_dist
    }

def add_alert(feedback_id, alert_type, alert_message):
    """
    Add an alert to the alerts table
    """
    conn = sqlite3.connect('mess_feedback.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO alerts (feedback_id, alert_type, alert_message)
        VALUES (?, ?, ?)
    ''', (feedback_id, alert_type, alert_message))
    conn.commit()
    conn.close()
    print(f"✅ Alert added for feedback ID: {feedback_id}")

def get_active_alerts():
    """
    Get all unresolved alerts
    """
    conn = sqlite3.connect('mess_feedback.db')
    c = conn.cursor()
    c.execute('''
        SELECT a.*, f.rating, f.comment 
        FROM alerts a 
        JOIN feedback f ON a.feedback_id = f.id 
        WHERE a.resolved = FALSE 
        ORDER BY a.timestamp DESC
    ''')
    data = c.fetchall()
    conn.close()
    return data

def mark_alert_resolved(alert_id):
    """
    Mark an alert as resolved
    """
    conn = sqlite3.connect('mess_feedback.db')
    c = conn.cursor()
    c.execute('''
        UPDATE alerts SET resolved = TRUE WHERE id = ?
    ''', (alert_id,))
    conn.commit()
    conn.close()
    print(f"✅ Alert {alert_id} marked as resolved")

def cleanup_old_feedback(days=30):
    """
    Clean up feedback older than specified days (for maintenance)
    """
    conn = sqlite3.connect('mess_feedback.db')
    c = conn.cursor()
    c.execute('''
        DELETE FROM feedback 
        WHERE date(timestamp) < date('now', '-' || ? || ' days')
    ''', (days,))
    deleted_count = c.rowcount
    conn.commit()
    conn.close()
    print(f"✅ Cleaned up {deleted_count} old feedback entries")
    return deleted_count

# Test the database connection and initialization
if __name__ == "__main__":
    init_db()
    
    # Test adding sample data
    sample_feedback = [
        (4, "Food was good today", False, "positive", 0.8),
        (2, "Found hair in food, very disappointed", False, "negative", -0.9),
        (3, "Food was okay, could be better", True, "neutral", 0.1),
        (5, "Excellent meal! Loved the dessert", False, "positive", 0.95),
        (1, "Terrible quality, will complain to management", True, "negative", -0.85)
    ]
    
    conn = sqlite3.connect('mess_feedback.db')
    c = conn.cursor()
    
    # Clear any existing test data
    c.execute('DELETE FROM feedback')
    
    # Add test feedback
    for rating, comment, anonymous, sentiment, score in sample_feedback:
        c.execute('''
            INSERT INTO feedback (rating, comment, anonymous, sentiment, sentiment_score)
            VALUES (?, ?, ?, ?, ?)
        ''', (rating, comment, anonymous, sentiment, score))
    
    conn.commit()
    
    # Display test data
    c.execute('SELECT * FROM feedback')
    test_data = c.fetchall()
    print("\n📊 Sample Test Data:")
    for row in test_data:
        print(f"ID: {row[0]}, Rating: {row[1]}, Comment: {row[2][:30]}..., Sentiment: {row[6]}")
    
    # Show statistics
    stats = get_feedback_stats()
    print(f"\n📈 Statistics:")
    print(f"Average Rating: {stats['avg_rating']}")
    print(f"Total Feedback: {stats['total_feedback']}")
    print(f"Sentiment Distribution: {stats['sentiment_dist']}")
    
    conn.close()