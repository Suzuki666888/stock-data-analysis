"""
Learning system for Deep Quant AI educational content.
Manages courses, lessons, progress tracking, and achievements.
"""
import streamlit as st
from typing import Optional, Dict, List
from datetime import datetime
from utils.database import Database


class LearningManager:
    """Manage learning courses, lessons, and user progress"""
    
    def __init__(self):
        self.db = Database()
    
    # Course Management
    def get_all_courses(self) -> List[Dict]:
        """Get all active courses"""
        query = """
        SELECT * FROM learning_courses 
        WHERE is_active = TRUE 
        ORDER BY display_order
        """
        results = self.db.execute_query(query, fetch_all=True)
        return [dict(row) for row in results] if results else []
    
    def get_course_by_id(self, course_id: int) -> Optional[Dict]:
        """Get course details by ID"""
        query = "SELECT * FROM learning_courses WHERE id = %s"
        result = self.db.execute_query(query, (course_id,), fetch_one=True)
        return dict(result) if result else None
    
    # Lesson Management
    def get_course_lessons(self, course_id: int) -> List[Dict]:
        """Get all lessons for a course"""
        query = """
        SELECT * FROM learning_lessons 
        WHERE course_id = %s 
        ORDER BY display_order, lesson_number
        """
        results = self.db.execute_query(query, (course_id,), fetch_all=True)
        return [dict(row) for row in results] if results else []
    
    def get_lesson_by_id(self, lesson_id: int) -> Optional[Dict]:
        """Get lesson details by ID"""
        query = "SELECT * FROM learning_lessons WHERE id = %s"
        result = self.db.execute_query(query, (lesson_id,), fetch_one=True)
        return dict(result) if result else None
    
    def check_lesson_unlocked(self, user_id: int, lesson_id: int) -> bool:
        """Check if a lesson is unlocked for the user"""
        lesson = self.get_lesson_by_id(lesson_id)
        if not lesson:
            return False
        
        # First lesson is always unlocked
        if lesson['lesson_number'] == 1:
            return True
        
        # Check if prerequisite lesson is completed
        if lesson['requires_lesson_id']:
            prereq_status = self.get_user_lesson_progress(user_id, lesson['requires_lesson_id'])
            if prereq_status and prereq_status['status'] == 'completed':
                return True
            return False
        
        # If no prerequisite, check if previous lesson is completed
        prev_lesson_query = """
        SELECT id FROM learning_lessons 
        WHERE course_id = %s AND lesson_number = %s
        """
        prev_result = self.db.execute_query(
            prev_lesson_query, 
            (lesson['course_id'], lesson['lesson_number'] - 1),
            fetch_one=True
        )
        
        if prev_result:
            prev_status = self.get_user_lesson_progress(user_id, prev_result['id'])
            return prev_status and prev_status['status'] == 'completed'
        
        return True
    
    # User Progress Management
    def get_user_lesson_progress(self, user_id: int, lesson_id: int) -> Optional[Dict]:
        """Get user's progress for a specific lesson"""
        query = """
        SELECT * FROM user_lesson_progress 
        WHERE user_id = %s AND lesson_id = %s
        """
        result = self.db.execute_query(query, (user_id, lesson_id), fetch_one=True)
        return dict(result) if result else None
    
    def get_user_course_progress(self, user_id: int, course_id: int) -> Dict:
        """Get user's overall progress for a course"""
        lessons = self.get_course_lessons(course_id)
        total_lessons = len(lessons)
        
        if total_lessons == 0:
            return {
                'total_lessons': 0,
                'completed_lessons': 0,
                'in_progress_lessons': 0,
                'completion_percentage': 0,
                'total_time_spent': 0
            }
        
        completed = 0
        in_progress = 0
        total_time = 0
        
        for lesson in lessons:
            progress = self.get_user_lesson_progress(user_id, lesson['id'])
            if progress:
                if progress['status'] == 'completed':
                    completed += 1
                elif progress['status'] == 'in_progress':
                    in_progress += 1
                total_time += progress.get('time_spent_minutes', 0)
        
        return {
            'total_lessons': total_lessons,
            'completed_lessons': completed,
            'in_progress_lessons': in_progress,
            'completion_percentage': (completed / total_lessons * 100) if total_lessons > 0 else 0,
            'total_time_spent': total_time
        }
    
    def start_lesson(self, user_id: int, lesson_id: int) -> bool:
        """Mark a lesson as started"""
        try:
            query = """
            INSERT INTO user_lesson_progress (user_id, lesson_id, status, started_at)
            VALUES (%s, %s, 'in_progress', CURRENT_TIMESTAMP)
            ON CONFLICT (user_id, lesson_id) DO UPDATE
            SET status = 'in_progress', 
                started_at = COALESCE(user_lesson_progress.started_at, CURRENT_TIMESTAMP),
                updated_at = CURRENT_TIMESTAMP
            """
            self.db.execute_query(query, (user_id, lesson_id))
            return True
        except Exception as e:
            st.error(f"Error starting lesson: {str(e)}")
            return False
    
    def complete_lesson(self, user_id: int, lesson_id: int, quiz_score: int = None) -> bool:
        """Mark a lesson as completed"""
        try:
            query = """
            INSERT INTO user_lesson_progress 
            (user_id, lesson_id, status, started_at, completed_at, quiz_score)
            VALUES (%s, %s, 'completed', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, %s)
            ON CONFLICT (user_id, lesson_id) DO UPDATE
            SET status = 'completed',
                completed_at = CURRENT_TIMESTAMP,
                quiz_score = COALESCE(%s, user_lesson_progress.quiz_score),
                updated_at = CURRENT_TIMESTAMP
            """
            self.db.execute_query(query, (user_id, lesson_id, quiz_score, quiz_score))
            
            # Check if achievement should be awarded
            self._check_and_award_achievements(user_id, lesson_id)
            
            return True
        except Exception as e:
            st.error(f"Error completing lesson: {str(e)}")
            return False
    
    def update_time_spent(self, user_id: int, lesson_id: int, minutes: int):
        """Update time spent on a lesson"""
        try:
            query = """
            UPDATE user_lesson_progress 
            SET time_spent_minutes = time_spent_minutes + %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE user_id = %s AND lesson_id = %s
            """
            self.db.execute_query(query, (minutes, user_id, lesson_id))
        except Exception as e:
            st.error(f"Error updating time spent: {str(e)}")
    
    # Achievement System
    def _check_and_award_achievements(self, user_id: int, lesson_id: int):
        """Check and award achievements based on progress"""
        lesson = self.get_lesson_by_id(lesson_id)
        if not lesson:
            return
        
        course_id = lesson['course_id']
        progress = self.get_user_course_progress(user_id, course_id)
        
        # Award "First Lesson" achievement
        if progress['completed_lessons'] == 1:
            self.award_achievement(
                user_id=user_id,
                achievement_type='first_lesson',
                achievement_name='First Step',
                achievement_name_zh='第一步',
                description='Completed your first lesson',
                icon='🎯'
            )
        
        # Award "Course Complete" achievement
        if progress['completed_lessons'] == progress['total_lessons']:
            self.award_achievement(
                user_id=user_id,
                achievement_type=f'course_complete_{course_id}',
                achievement_name='Course Master',
                achievement_name_zh='课程大师',
                description=f'Completed all lessons in the course',
                icon='🏆'
            )
        
        # Award "Fast Learner" for completing 5 lessons
        if progress['completed_lessons'] == 5:
            self.award_achievement(
                user_id=user_id,
                achievement_type='fast_learner',
                achievement_name='Fast Learner',
                achievement_name_zh='快速学习者',
                description='Completed 5 lessons',
                icon='⚡'
            )
    
    def award_achievement(
        self, 
        user_id: int, 
        achievement_type: str,
        achievement_name: str,
        achievement_name_zh: str,
        description: str,
        icon: str,
        metadata: Dict = None
    ) -> bool:
        """Award an achievement to a user"""
        try:
            query = """
            INSERT INTO user_achievements 
            (user_id, achievement_type, achievement_name, achievement_name_zh, description, icon, metadata)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (user_id, achievement_type) DO NOTHING
            RETURNING id
            """
            result = self.db.execute_query(
                query, 
                (user_id, achievement_type, achievement_name, achievement_name_zh, description, icon, metadata),
                fetch_one=True
            )
            
            # Show notification if new achievement
            if result:
                st.success(f"🎉 New Achievement Unlocked: {icon} {achievement_name}!")
            
            return result is not None
        except Exception as e:
            st.error(f"Error awarding achievement: {str(e)}")
            return False
    
    def get_user_achievements(self, user_id: int) -> List[Dict]:
        """Get all achievements earned by a user"""
        query = """
        SELECT * FROM user_achievements 
        WHERE user_id = %s 
        ORDER BY earned_at DESC
        """
        results = self.db.execute_query(query, (user_id,), fetch_all=True)
        return [dict(row) for row in results] if results else []


def render_learning_dashboard(user_id: int):
    """Render the learning dashboard"""
    lm = LearningManager()
    
    st.markdown("## 📚 Learning Center")
    st.caption("Master quantitative trading through structured courses")
    
    # User achievements summary
    achievements = lm.get_user_achievements(user_id)
    if achievements:
        st.markdown("### 🏆 Your Achievements")
        cols = st.columns(min(len(achievements), 5))
        for idx, achievement in enumerate(achievements[:5]):
            with cols[idx]:
                st.markdown(f"{achievement['icon']}")
                st.caption(achievement['achievement_name'])
    
    st.markdown("---")
    
    # Available courses
    courses = lm.get_all_courses()
    
    if not courses:
        st.info("📖 Learning content coming soon! Stay tuned for comprehensive trading courses.")
        return
    
    st.markdown("### 📖 Available Courses")
    
    for course in courses:
        with st.expander(f"{'📘' if course['difficulty'] == 'beginner' else '📙' if course['difficulty'] == 'intermediate' else '📕'} {course['title']}", expanded=False):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**{course['title_zh']}**")
                st.caption(course.get('description', ''))
                
                # Progress bar
                progress = lm.get_user_course_progress(user_id, course['id'])
                st.progress(progress['completion_percentage'] / 100)
                st.caption(
                    f"{progress['completed_lessons']}/{progress['total_lessons']} lessons completed "
                    f"({progress['completion_percentage']:.0f}%)"
                )
            
            with col2:
                st.metric("Difficulty", course['difficulty'].capitalize())
                if course.get('estimated_hours'):
                    st.metric("Duration", f"{course['estimated_hours']}h")
            
            # Start/Continue button
            if progress['completed_lessons'] == 0:
                if st.button(f"Start Course", key=f"start_{course['id']}", use_container_width=True):
                    st.session_state.selected_course = course['id']
                    st.rerun()
            elif progress['completion_percentage'] < 100:
                if st.button(f"Continue Learning", key=f"continue_{course['id']}", use_container_width=True):
                    st.session_state.selected_course = course['id']
                    st.rerun()
            else:
                st.success("✅ Completed")


def render_course_content(user_id: int, course_id: int):
    """Render individual course content with lessons"""
    lm = LearningManager()
    
    course = lm.get_course_by_id(course_id)
    if not course:
        st.error("Course not found")
        return
    
    # Back button
    if st.button("← Back to Learning Center", use_container_width=True):
        if 'selected_course' in st.session_state:
            del st.session_state.selected_course
        if 'selected_lesson' in st.session_state:
            del st.session_state.selected_lesson
        st.rerun()
    
    st.markdown(f"# {course['title']}")
    st.caption(course['title_zh'])
    
    # Course progress
    progress = lm.get_user_course_progress(user_id, course_id)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Progress", f"{progress['completion_percentage']:.0f}%")
    with col2:
        st.metric("Completed", f"{progress['completed_lessons']}/{progress['total_lessons']}")
    with col3:
        st.metric("Time Spent", f"{progress['total_time_spent']}min")
    
    st.markdown("---")
    
    # Lessons list
    st.markdown("### 📝 Lessons")
    
    lessons = lm.get_course_lessons(course_id)
    
    for lesson in lessons:
        is_unlocked = lm.check_lesson_unlocked(user_id, lesson['id'])
        user_progress = lm.get_user_lesson_progress(user_id, lesson['id'])
        
        # Lesson status icon
        if user_progress and user_progress['status'] == 'completed':
            status_icon = "✅"
            status_text = "Completed"
        elif user_progress and user_progress['status'] == 'in_progress':
            status_icon = "🔄"
            status_text = "In Progress"
        elif is_unlocked:
            status_icon = "🔓"
            status_text = "Available"
        else:
            status_icon = "🔒"
            status_text = "Locked"
        
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.markdown(f"{status_icon} **Lesson {lesson['lesson_number']}: {lesson['title']}**")
            st.caption(lesson['title_zh'])
        
        with col2:
            if lesson.get('estimated_minutes'):
                st.caption(f"⏱️ {lesson['estimated_minutes']}min")
        
        with col3:
            if is_unlocked:
                if st.button("Start" if not user_progress else "Continue", key=f"lesson_{lesson['id']}", use_container_width=True):
                    st.session_state.selected_lesson = lesson['id']
                    lm.start_lesson(user_id, lesson['id'])
                    st.rerun()
            else:
                st.button("🔒 Locked", disabled=True, use_container_width=True)
