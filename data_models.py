
import pandas as pd
import numpy as np
from datetime import datetime

class SimpleSubject:
    """Simple subject model"""
    def __init__(self, name, difficulty, priority, current_score):
        self.name = name
        self.difficulty = difficulty  # 1-5 scale
        self.priority = priority      # 1-5 scale
        self.current_score = current_score  # 0-100
        
    def calculate_weekly_hours(self, total_weekly_hours, total_subjects):
        """Calculate recommended weekly study hours for this subject"""
        base_hours = total_weekly_hours / total_subjects
        
        # Add bonus hours for difficulty and priority
        difficulty_bonus = (self.difficulty - 3) * 0.5
        priority_bonus = (self.priority - 3) * 0.3
        
        total_hours = base_hours + difficulty_bonus + priority_bonus
        return max(1.0, round(total_hours, 1))  # Minimum 1 hour
    
    def predict_improvement(self, weekly_hours, weeks=12):
        """Simple improvement prediction"""
        # Basic formula: more hours = more improvement
        weekly_improvement = weekly_hours * 0.5  # 0.5% per study hour
        total_improvement = weekly_improvement * weeks
        
        # Cap improvement based on current score (harder to improve when score is high)
        max_possible = (100 - self.current_score) * 0.8  # Max 80% of remaining points
        
        return min(total_improvement, max_possible)

class SimpleScheduler:
    """Simple scheduling logic"""
    
    @staticmethod
    def create_weekly_schedule(subjects, total_hours):
        """Create a simple weekly schedule"""
        if not subjects:
            return pd.DataFrame()
        
        schedule_data = []
        
        for subject in subjects:
            weekly_hours = subject.calculate_weekly_hours(total_hours, len(subjects))
            predicted_improvement = subject.predict_improvement(weekly_hours)
            
            schedule_data.append({
                'Subject': subject.name,
                'Weekly Hours': weekly_hours,
                'Daily Average': round(weekly_hours / 7, 1),
                'Difficulty': subject.difficulty,
                'Priority': subject.priority,
                'Current Score': subject.current_score,
                'Predicted Improvement': round(predicted_improvement, 1)
            })
        
        return pd.DataFrame(schedule_data)
    
    @staticmethod
    def create_daily_breakdown(schedule_df):
        """Create a simple daily study breakdown"""
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_data = []
        
        for day in days:
            if day == 'Sunday':
                # Light review day
                total_hours = schedule_df['Weekly Hours'].sum() * 0.1
                subjects_text = "Light review of all subjects"
            else:
                # Regular study days
                daily_hours = schedule_df['Weekly Hours'] / 6  # Distribute over 6 days
                subjects_list = []
                
                for _, row in schedule_df.iterrows():
                    subject_time = daily_hours[row.name]
                    if subject_time >= 0.5:  # Only show if 30+ minutes
                        subjects_list.append(f"{row['Subject']} ({subject_time:.1f}h)")
                
                total_hours = daily_hours.sum()
                subjects_text = ', '.join(subjects_list) if subjects_list else "No study"
            
            daily_data.append({
                'Day': day,
                'Total Hours': round(total_hours, 1),
                'Subjects': subjects_text
            })
        
        return pd.DataFrame(daily_data)

class StudyTips:
    """Simple study tips based on learning styles"""
    
    TIPS = {
        'Visual': [
            "Use colorful highlighters and pens",
            "Create charts, graphs, and diagrams", 
            "Watch educational videos",
            "Make mind maps for complex topics",
            "Use flashcards with pictures"
        ],
        'Auditory': [
            "Read your notes out loud",
            "Listen to educational podcasts",
            "Join study groups for discussion",
            "Record yourself explaining concepts",
            "Use rhymes and songs to remember facts"
        ],
        'Reading/Writing': [
            "Take detailed written notes",
            "Rewrite important concepts",
            "Create written summaries",
            "Use lists and bullet points",
            "Write practice essays and answers"
        ],
        'Hands-on': [
            "Do lots of practice problems",
            "Use physical flashcards",
            "Take breaks to move around",
            "Create models or demonstrations",
            "Study in different locations"
        ]
    }
    
    @classmethod
    def get_tips(cls, learning_style):
        """Get study tips for a specific learning style"""
        return cls.TIPS.get(learning_style, cls.TIPS['Visual'])
    
    @classmethod
    def get_subject_specific_tips(cls, subject_name, difficulty_level):
        """Get subject-specific study tips"""
        general_tips = [
            "Break study sessions into 25-50 minute chunks",
            "Take 5-10 minute breaks between sessions",
            "Review material within 24 hours of learning",
            "Test yourself regularly instead of just re-reading"
        ]
        
        if difficulty_level >= 4:
            general_tips.extend([
                "Start with easier concepts, then build up",
                "Seek help from teachers or tutors",
                "Form study groups with classmates",
                "Practice problems daily, not just before tests"
            ])
        
        return general_tips

class ProgressTracker:
    """Simple progress tracking"""
    
    @staticmethod
    def calculate_projected_scores(subjects, weeks_ahead=12):
        """Calculate projected scores for subjects"""
        progress_data = []
        
        for subject in subjects:
            current_score = subject.current_score
            weekly_hours = subject.calculate_weekly_hours(20, len(subjects))  # Assume 20 total hours
            
            # Simple projection: 0.5% improvement per study hour per week
            weekly_improvement = weekly_hours * 0.5
            
            for week in [0, 4, 8, 12]:  # Show milestones
                if week == 0:
                    projected_score = current_score
                else:
                    total_improvement = weekly_improvement * week
                    # Diminishing returns as score gets higher
                    difficulty_factor = (100 - current_score) / 100
                    adjusted_improvement = total_improvement * difficulty_factor
                    projected_score = min(100, current_score + adjusted_improvement)
                
                progress_data.append({
                    'Week': week,
                    'Subject': subject.name,
                    'Projected Score': round(projected_score, 1)
                })
        
        return pd.DataFrame(progress_data)

# Utility functions
def create_subject_from_dict(subject_dict):
    """Create a SimpleSubject from a dictionary"""
    return SimpleSubject(
        name=subject_dict['name'],
        difficulty=subject_dict['difficulty'],
        priority=subject_dict['priority'],
        current_score=subject_dict['current_score']
    )

def get_sample_subjects():
    """Return sample subjects for testing"""
    return [
        {'name': 'Mathematics', 'difficulty': 4, 'priority': 5, 'current_score': 75},
        {'name': 'Science', 'difficulty': 3, 'priority': 4, 'current_score': 80},
        {'name': 'English', 'difficulty': 2, 'priority': 3, 'current_score': 85},
        {'name': 'History', 'difficulty': 2, 'priority': 2, 'current_score': 78}
    ]

def validate_subject_data(name, difficulty, priority, current_score):
    """Validate subject input data"""
    errors = []
    
    if not name or len(name.strip()) == 0:
        errors.append("Subject name cannot be empty")
    
    if not 1 <= difficulty <= 5:
        errors.append("Difficulty must be between 1 and 5")
    
    if not 1 <= priority <= 5:
        errors.append("Priority must be between 1 and 5")
    
    if not 0 <= current_score <= 100:
        errors.append("Current score must be between 0 and 100")
    
    return errors

# Export main classes and functions
__all__ = [
    'SimpleSubject', 
    'SimpleScheduler', 
    'StudyTips', 
    'ProgressTracker',
    'create_subject_from_dict',
    'get_sample_subjects',
    'validate_subject_data'
]