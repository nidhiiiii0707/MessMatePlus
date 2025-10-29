from sentiment_analysis import analyze_sentiment

def check_alerts(rating, comment):
    """
    Check for various types of alerts based on rating and comment
    """
    alerts = []
    
    # Rule-based alerts
    if rating < 3:
        alerts.append("LOW_RATING")
    
    if rating == 1:
        alerts.append("CRITICAL_RATING")
    
    # Sentiment-based alerts
    if comment:
        sentiment, score = analyze_sentiment(comment)
        
        if sentiment == "negative" and score < -0.5:
            alerts.append("NEGATIVE_SENTIMENT")
        
        # Check for specific urgent keywords
        urgent_keywords = ['hair', 'worm', 'insect', 'broken', 'glass', 'blood']
        comment_lower = comment.lower()
        if any(keyword in comment_lower for keyword in urgent_keywords):
            alerts.append("URGENT_ISSUE")
    
    return alerts


def calculate_hygiene_score(feedback_data):
    """
    Calculate hygiene score based on feedback data
    Returns a score from 0-100 (100 = perfect hygiene)
    """
    hygiene_keywords = ['dirty', 'unclean', 'hair', 'worm', 'insect', 'contaminated', 'filthy', 'mold', 'rotten']
    total_feedback = len(feedback_data)
    
    if total_feedback == 0:
        return 100  # Perfect score if no feedback
    
    hygiene_issues = 0
    for feedback in feedback_data:
        comment = feedback[2] or ""  # comment is at index 2
        rating = feedback[1]  # rating is at index 1
        
        # Check for hygiene-related keywords in comments
        if any(keyword in comment.lower() for keyword in hygiene_keywords):
            hygiene_issues += 1
        # Also consider low ratings as potential hygiene issues
        elif rating <= 2:
            hygiene_issues += 0.5  # Partial issue for low ratings without specific keywords
    
    hygiene_score = 100 - (hygiene_issues / total_feedback * 100)
    return max(hygiene_score, 0)  # Ensure score doesn't go below 0


def check_hygiene_alerts(hygiene_score):
    """
    Check if hygiene score triggers any alerts
    """
    alerts = []
    
    if hygiene_score < 80:
        alerts.append("LOW_HYGIENE_SCORE")
    
    if hygiene_score < 60:
        alerts.append("CRITICAL_HYGIENE_ISSUE")
    
    return alerts


# Test function
def test_alerts():
    test_cases = [
        (1, "Found a worm in my salad!"),
        (4, "Food was great today"),
        (2, "The food was okay"),
        (3, "There was hair in my food, disgusting")
    ]
    
    print("=== Testing Alert System ===")
    for rating, comment in test_cases:
        alerts = check_alerts(rating, comment)
        print(f"Rating: {rating}, Comment: '{comment}' -> Alerts: {alerts}")


def test_hygiene_score():
    """
    Test the hygiene score calculation
    """
    print("\n=== Testing Hygiene Score ===")
    
    # Sample feedback data (id, rating, comment, timestamp, anonymous, sentiment, sentiment_score)
    test_feedback = [
        (1, 4, "Food was clean and good", None, False, "positive", 0.8),
        (2, 1, "Found hair in food, dirty kitchen", None, False, "negative", -0.9),
        (3, 3, "Food was okay", None, True, "neutral", 0.1),
        (4, 2, "Unclean plates and utensils", None, False, "negative", -0.7),
        (5, 5, "Excellent and hygienic", None, False, "positive", 0.9)
    ]
    
    hygiene_score = calculate_hygiene_score(test_feedback)
    hygiene_alerts = check_hygiene_alerts(hygiene_score)
    
    print(f"Hygiene Score: {hygiene_score:.1f}/100")
    print(f"Hygiene Alerts: {hygiene_alerts}")
    
    # Test with perfect feedback
    perfect_feedback = [
        (1, 5, "Great food", None, False, "positive", 0.8),
        (2, 4, "Nice meal", None, False, "positive", 0.6)
    ]
    
    perfect_score = calculate_hygiene_score(perfect_feedback)
    print(f"Perfect Scenario Score: {perfect_score:.1f}/100")


if __name__ == "__main__":
    test_alerts()
    test_hygiene_score()