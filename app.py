import streamlit as st
import database as db
import alerts
from sentiment_analysis import analyze_sentiment

# Initialize database (this will run when the app starts)
db.init_db()

# Set page configuration
st.set_page_config(
    page_title="MessMate+",
    page_icon="🍽️",
    layout="wide"
)

# Main app
st.title("🍽️ MessMate+")
st.subheader("Student Mess Feedback & Rating Portal")

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Submit Feedback", "View Feedback", "Dashboard", "Alerts"])

if page == "Submit Feedback":
    st.header("📝 Submit Your Feedback")
    
    with st.form("feedback_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            rating = st.slider("Meal Rating", 1, 5, 3, 
                              help="1 = Very Poor, 5 = Excellent")
            anonymous = st.checkbox("Submit Anonymously")
        
        with col2:
            comment = st.text_area("Comments (Optional)", 
                                  placeholder="Share your experience...",
                                  height=100)
            # Photo upload feature
            uploaded_photo = st.file_uploader("Upload Photo (Optional)", 
                                            type=['jpg', 'png', 'jpeg'],
                                            help="Upload photo evidence for your complaint")
        
        submitted = st.form_submit_button("Submit Feedback")

        if submitted:
            if not comment.strip():
                comment = None
            
            # Handle photo upload
            photo_data = None
            if uploaded_photo is not None:
                # Read the photo file as binary data
                photo_data = uploaded_photo.getvalue()
                st.success(f"📸 Photo uploaded: {uploaded_photo.name}")
            
            # Analyze sentiment
            sentiment, sentiment_score = analyze_sentiment(comment)
            
            # Add to database
            feedback_id = db.add_feedback(
                rating=rating,
                comment=comment,
                photo=photo_data,
                anonymous=anonymous,
                sentiment=sentiment,
                sentiment_score=sentiment_score
            )
            
            # Check for alerts
            alert_list = alerts.check_alerts(rating, comment)
            
            st.success("✅ Feedback submitted successfully!")
            
            # Show sentiment analysis result
            sentiment_emoji = {
                "positive": "😊",
                "negative": "😞", 
                "neutral": "😐"
            }
            st.info(f"Sentiment: {sentiment} {sentiment_emoji.get(sentiment, '')} (Score: {sentiment_score:.2f})")
            
            # Show alerts if any
            if alert_list:
                st.warning("🚨 Alerts Generated:")
                for alert in alert_list:
                    st.write(f"- {alert}")
                    # Add alert to database
                    db.add_alert(feedback_id, alert, f"Alert for rating {rating}")

elif page == "View Feedback":
    st.header("📊 All Feedback")
    
    if st.button("Refresh Data"):
        st.rerun()
    
    data = db.get_all_feedback()
    
    if not data:
        st.info("No feedback submitted yet.")
    else:
        for row in data:
            with st.container():
                col1, col2 = st.columns([1, 4])
                
                with col1:
                    st.write(f"**Rating:** {row[1]}⭐")
                    st.write(f"**Sentiment:** {row[5] or 'N/A'}")
                    
                    # Show photo indicator if photo exists
                    if row[3]:  # if photo data exists
                        st.write("📷 **Photo Attached**")
                
                with col2:
                    if row[2]:  # if comment exists
                        st.write(f"**Comment:** {row[2]}")
                    st.write(f"**Date:** {row[3]}")
                    if row[4]:  # if anonymous
                        st.write("**Submitted Anonymously**")
                
                st.divider()

elif page == "Dashboard":
    st.header("📈 Dashboard")
    
    stats = db.get_feedback_stats()
    all_feedback = db.get_all_feedback()
    
    # Calculate hygiene score
    hygiene_score = alerts.calculate_hygiene_score(all_feedback)
    hygiene_alerts = alerts.check_hygiene_alerts(hygiene_score)
    
    # Display statistics with hygiene score
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Average Rating", f"{stats['avg_rating']} ⭐")
    
    with col2:
        st.metric("Total Feedback", stats['total_feedback'])
    
    with col3:
        # Color code the hygiene score
        if hygiene_score >= 80:
            st.metric("Hygiene Score", f"{hygiene_score:.1f}/100", delta="Good")
        elif hygiene_score >= 60:
            st.metric("Hygiene Score", f"{hygiene_score:.1f}/100", delta="Needs Attention", delta_color="off")
        else:
            st.metric("Hygiene Score", f"{hygiene_score:.1f}/100", delta="Critical", delta_color="inverse")
    
    with col4:
        st.metric("Sentiment Distribution", str(stats['sentiment_dist']))
    
    # Show hygiene alerts if any
    if hygiene_alerts:
        st.error("🚨 Hygiene Alerts:")
        for alert in hygiene_alerts:
            if "CRITICAL" in alert:
                st.error(f"🔴 {alert} - Immediate attention required!")
            else:
                st.warning(f"🟡 {alert} - Monitor closely")
    
    # Hygiene score explanation
    with st.expander("ℹ️ About Hygiene Score"):
        st.write("""
        **Hygiene Score Calculation:**
        - **100/100**: Perfect - No hygiene issues reported
        - **80-99**: Good - Minimal hygiene concerns
        - **60-79**: Fair - Needs attention
        - **Below 60**: Poor - Critical issues detected
        
        The score is based on:
        - Hygiene-related keywords in feedback (hair, worm, dirty, unclean, etc.)
        - Low ratings (1-2 stars) indicating dissatisfaction
        - Frequency of hygiene complaints
        """)
    
    # Show recent feedback
    st.subheader("Recent Feedback")
    recent_data = db.get_recent_feedback(5)
    
    if not recent_data:
        st.info("No feedback submitted yet.")
    else:
        for row in recent_data:
            photo_indicator = " 📷" if row[3] else ""  # Show photo indicator
            sentiment_emoji = {
                "positive": "😊",
                "negative": "😞",
                "neutral": "😐"
            }.get(row[5] or "neutral", "😐")
            
            st.write(f"**{row[1]}⭐{photo_indicator}** {sentiment_emoji} - {row[2] or 'No comment'} - *{row[3]}*")

elif page == "Alerts":
    st.header("🚨 Active Alerts")
    
    active_alerts = db.get_active_alerts()
    all_feedback = db.get_all_feedback()
    hygiene_score = alerts.calculate_hygiene_score(all_feedback)
    hygiene_alerts = alerts.check_hygiene_alerts(hygiene_score)
    
    # Show hygiene alerts first
    if hygiene_alerts:
        st.error("🔴 Hygiene Alerts")
        for alert in hygiene_alerts:
            if "CRITICAL" in alert:
                st.error(f"**{alert}** - Hygiene Score: {hygiene_score:.1f}/100")
            else:
                st.warning(f"**{alert}** - Hygiene Score: {hygiene_score:.1f}/100")
        st.divider()
    
    # Show individual feedback alerts
    if not active_alerts and not hygiene_alerts:
        st.success("🎉 No active alerts! Everything looks good.")
    elif not active_alerts and hygiene_alerts:
        st.info("No individual feedback alerts, but hygiene issues detected above.")
    else:
        st.subheader("Individual Feedback Alerts")
        for alert in active_alerts:
            with st.container():
                alert_color = "🔴" if "CRITICAL" in alert[2] or "URGENT" in alert[2] else "🟡"
                st.error(f"**{alert_color} {alert[2]} Alert**")
                st.write(f"**Message:** {alert[3]}")
                st.write(f"**Feedback:** Rating {alert[6]} - '{alert[7]}'")
                st.write(f"**Time:** {alert[4]}")
                
                if st.button(f"Mark as Resolved", key=alert[0]):
                    db.mark_alert_resolved(alert[0])
                    st.rerun()
                
                st.divider()

# Footer
st.sidebar.markdown("---")
st.sidebar.info("MessMate+ v1.0 | Enhanced Mess Complaint System")