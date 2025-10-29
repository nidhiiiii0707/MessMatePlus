def analyze_sentiment(comment):
    """
    Simple sentiment analysis without external libraries
    """
    if not comment or not isinstance(comment, str) or comment.strip() == "":
        return "neutral", 0.0
    
    comment_lower = comment.lower()
    
    # Simple keyword-based sentiment analysis
    positive_words = ['good', 'great', 'excellent', 'amazing', 'love', 'nice', 'best', 'awesome', 'delicious', 'fresh', 'clean', 'thank', 'perfect', 'happy']
    negative_words = ['bad', 'terrible', 'awful', 'disgusting', 'hair', 'worm', 'dirty', 'poor', 'worst', 'complaint', 'broken', 'issue', 'problem', 'sorry', 'disappointed']
    
    positive_count = sum(1 for word in positive_words if word in comment_lower)
    negative_count = sum(1 for word in negative_words if word in comment_lower)
    
    if negative_count > positive_count:
        return "negative", -0.8
    elif positive_count > negative_count:
        return "positive", 0.8
    else:
        return "neutral", 0.0

def test_sentiment():
    test_comments = [
        "The food was amazing today!",
        "Found hair in my food, disgusting",
        "Food was okay, nothing special",
        "Terrible quality, will complain"
    ]
    
    for comment in test_comments:
        sentiment, score = analyze_sentiment(comment)
        print(f"'{comment}' -> {sentiment} (score: {score:.2f})")

if __name__ == "__main__":
    test_sentiment()