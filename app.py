import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px

# Set page configuration
st.set_page_config(
    page_title="Simple Study Planner",
    page_icon="📚",
    layout="wide"
)

# Simple CSS styling
st.markdown("""
<style>
    .main-title {
        text-align: center;
        color: #4A90E2;
        font-size: 2.5rem;
        margin-bottom: 1rem;
    }
    .subject-box {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #4A90E2;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'subjects' not in st.session_state:
    st.session_state.subjects = []

def calculate_study_hours(difficulty, priority, total_hours, num_subjects):
    """Simple calculation for study hours allocation"""
    base_hours = total_hours / num_subjects
    difficulty_bonus = (difficulty - 3) * 0.5  # Extra time for harder subjects
    priority_bonus = (priority - 3) * 0.3     # Extra time for important subjects
    
    allocated_hours = base_hours + difficulty_bonus + priority_bonus
    return max(1, round(allocated_hours, 1))  # Minimum 1 hour per subject

def generate_simple_schedule(subjects, total_weekly_hours):
    """Generate a simple weekly study schedule"""
    if not subjects:
        return pd.DataFrame()
    
    schedule_data = []
    total_allocated = 0
    
    for subject in subjects:
        hours = calculate_study_hours(
            subject['difficulty'], 
            subject['priority'], 
            total_weekly_hours, 
            len(subjects)
        )
        total_allocated += hours
        
        schedule_data.append({
            'Subject': subject['name'],
            'Weekly Hours': hours,
            'Difficulty': subject['difficulty'],
            'Priority': subject['priority'],
            'Current Score': subject['current_score']
        })
    
    if total_allocated > total_weekly_hours:
        adjustment_factor = total_weekly_hours / total_allocated
        for item in schedule_data:
            item['Weekly Hours'] = round(item['Weekly Hours'] * adjustment_factor, 1)
    
    return pd.DataFrame(schedule_data)

def main():
    # Title
    st.markdown('<h1 class="main-title">📚 Simple Study Planner</h1>', unsafe_allow_html=True)
    
    # Sidebar for inputs
    st.sidebar.header("📝 Study Settings")
    
    # Basic user inputs
    student_name = st.sidebar.text_input("Your Name", "Student")
    study_hours = st.sidebar.slider("Weekly Study Hours", 5, 40, 15)
    learning_style = st.sidebar.selectbox(
        "Learning Style", 
        ["Visual", "Auditory", "Reading/Writing", "Hands-on"]
    )
    
    # Subject input section
    st.sidebar.header("➕ Add Subject")
    with st.sidebar.form("add_subject"):
        subject_name = st.text_input("Subject Name")
        difficulty = st.slider("Difficulty (1=Easy, 5=Hard)", 1, 5, 3)
        priority = st.slider("Priority (1=Low, 5=High)", 1, 5, 3)
        current_score = st.slider("Current Score (%)", 0, 100, 70)
        
        if st.form_submit_button("Add Subject"):
            if subject_name:
                new_subject = {
                    'name': subject_name,
                    'difficulty': difficulty,
                    'priority': priority,
                    'current_score': current_score
                }
                st.session_state.subjects.append(new_subject)
                st.success(f"Added {subject_name}!")
    
    # Clear all subjects button
    if st.sidebar.button("Clear All Subjects"):
        st.session_state.subjects = []
        st.sidebar.success("All subjects cleared!")
    
    # Main content
    if st.session_state.subjects:
        # Display current subjects
        st.header(f"📖 {student_name}'s Subjects")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Current Subjects")
            for subject in st.session_state.subjects:
                st.markdown(f"""
                <div class="subject-box">
                    <strong>{subject['name']}</strong><br>
                    Difficulty: {'⭐' * subject['difficulty']}<br>
                    Priority: {'🔥' * subject['priority']}<br>
                    Current Score: {subject['current_score']}%
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.subheader("Quick Stats")
            avg_difficulty = np.mean([s['difficulty'] for s in st.session_state.subjects])
            avg_priority = np.mean([s['priority'] for s in st.session_state.subjects])
            avg_score = np.mean([s['current_score'] for s in st.session_state.subjects])
            
            st.metric("Number of Subjects", len(st.session_state.subjects))
            st.metric("Average Difficulty", f"{avg_difficulty:.1f}/5")
            st.metric("Average Priority", f"{avg_priority:.1f}/5")
            st.metric("Average Score", f"{avg_score:.1f}%")
        
        # Generate study schedule
        st.header("📅 Your Study Schedule")
        schedule_df = generate_simple_schedule(st.session_state.subjects, study_hours)
        
        st.dataframe(schedule_df, use_container_width=True)
        fig = px.pie(
            schedule_df, 
            values='Weekly Hours', 
            names='Subject',
            title="Weekly Study Time Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

        # Study tips based on learning style
        st.header("💡 Study Tips")
        tips = {
            'Visual': [
                "📊 Use colorful charts and diagrams",
                "🎥 Watch educational videos", 
                "📝 Create mind maps",
                "🌈 Use highlighters and colors"
            ],
            'Auditory': [
                "🎧 Listen to educational podcasts",
                "👥 Join study groups",
                "📢 Read notes aloud",
                "🎵 Use mnemonics and rhymes"
            ],
            'Reading/Writing': [
                "📖 Take detailed notes",
                "✍️ Rewrite key concepts",
                "📋 Make lists and outlines",
                "📚 Read multiple sources"
            ],
            'Hands-on': [
                "🔬 Do practice problems",
                "🎯 Use flashcards",
                "🚶 Take study breaks to move",
                "🛠️ Create physical models"
            ]
        }
        style_tips = tips.get(learning_style, tips['Visual'])
        for tip in style_tips:
            st.write(f"• {tip}")
    else:
        st.header("👋 Welcome to Simple Study Planner!")
        st.write("Use the sidebar to add your subjects and generate a study plan.")

if __name__ == "__main__":
    main()