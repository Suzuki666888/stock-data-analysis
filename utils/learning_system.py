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
        
        # Calculate global stats
        all_courses = self.get_all_courses()
        total_completed_lessons = 0
        completed_courses_count = 0
        
        for course in all_courses:
            course_progress = self.get_user_course_progress(user_id, course['id'])
            total_completed_lessons += course_progress['completed_lessons']
            if course_progress['completion_percentage'] == 100:
                completed_courses_count += 1
        
        # Award "First Step" achievement (first lesson ever)
        if total_completed_lessons == 1:
            self.award_achievement(
                user_id=user_id,
                achievement_type='first_lesson',
                achievement_name='First Step',
                achievement_name_zh='第一步',
                description='Completed your first lesson',
                icon='🎯'
            )
        
        # Award "Fast Learner" for completing 5 lessons
        if total_completed_lessons == 5:
            self.award_achievement(
                user_id=user_id,
                achievement_type='fast_learner',
                achievement_name='Fast Learner',
                achievement_name_zh='快速学习者',
                description='Completed 5 lessons',
                icon='⚡'
            )
        
        # Award "Bookworm" for completing 10 lessons
        if total_completed_lessons == 10:
            self.award_achievement(
                user_id=user_id,
                achievement_type='bookworm',
                achievement_name='Bookworm',
                achievement_name_zh='书虫',
                description='Completed 10 lessons',
                icon='📚'
            )
        
        # Award "Course Master" for completing a course
        if progress['completed_lessons'] == progress['total_lessons']:
            self.award_achievement(
                user_id=user_id,
                achievement_type=f'course_complete_{course_id}',
                achievement_name='Course Master',
                achievement_name_zh='课程大师',
                description=f'Completed all lessons in the course',
                icon='🏆'
            )
        
        # Award "Scholar" for completing 3 courses
        if completed_courses_count == 3:
            self.award_achievement(
                user_id=user_id,
                achievement_type='scholar',
                achievement_name='Scholar',
                achievement_name_zh='学者',
                description='Completed 3 courses',
                icon='🎓'
            )
        
        # Award "Expert" for completing all courses
        if completed_courses_count == len(all_courses) and len(all_courses) > 0:
            self.award_achievement(
                user_id=user_id,
                achievement_type='expert',
                achievement_name='Expert',
                achievement_name_zh='专家',
                description='Completed all available courses',
                icon='⭐'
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
    
    # Top navigation tabs
    tab1, tab2, tab3 = st.tabs(["📚 Courses", "🏆 Achievements", "📊 Progress"])
    
    with tab1:
        render_courses_tab(user_id, lm)
    
    with tab2:
        render_achievements_tab(user_id, lm)
    
    with tab3:
        render_progress_tab(user_id, lm)


def render_courses_tab(user_id: int, lm: LearningManager):
    """Render courses tab in learning dashboard"""
    st.markdown("## 📚 Learning Center")
    st.caption("Master quantitative trading through structured courses")
    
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


def render_achievements_tab(user_id: int, lm: LearningManager):
    """Render achievements tab in learning dashboard"""
    st.markdown("## 🏆 Achievements")
    st.caption("Track your learning milestones and earn badges")
    
    achievements = lm.get_user_achievements(user_id)
    
    # Get all courses to calculate total stats
    courses = lm.get_all_courses()
    total_completed_lessons = 0
    total_time_spent = 0
    
    for course in courses:
        progress = lm.get_user_course_progress(user_id, course['id'])
        total_completed_lessons += progress['completed_lessons']
        total_time_spent += progress['total_time_spent']
    
    # Overall stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Achievements", len(achievements))
    with col2:
        st.metric("Lessons Completed", total_completed_lessons)
    with col3:
        st.metric("Learning Time", f"{total_time_spent}min")
    
    st.markdown("---")
    
    if not achievements:
        st.info("🎯 Start learning to earn your first achievement!")
        st.markdown("""
        ### Available Achievements:
        - 🎯 **First Step**: Complete your first lesson
        - ⚡ **Fast Learner**: Complete 5 lessons
        - 🏆 **Course Master**: Complete an entire course
        - 📚 **Bookworm**: Complete 10 lessons
        - 🎓 **Scholar**: Complete 3 courses
        - ⭐ **Expert**: Complete all available courses
        """)
        return
    
    # Display earned achievements
    st.markdown("### 🎉 Earned Achievements")
    
    # Create grid layout for achievements
    cols = st.columns(3)
    for idx, achievement in enumerate(achievements):
        with cols[idx % 3]:
            with st.container():
                st.markdown(f"### {achievement['icon']}")
                st.markdown(f"**{achievement['achievement_name']}**")
                st.caption(achievement['achievement_name_zh'])
                st.caption(achievement.get('description', ''))
                st.caption(f"Earned: {achievement['earned_at'].strftime('%Y-%m-%d')}")
                st.markdown("---")
    
    # Show locked achievements (coming soon)
    st.markdown("### 🔒 Locked Achievements")
    
    all_achievement_types = {
        'first_lesson': ('🎯', 'First Step', '第一步'),
        'fast_learner': ('⚡', 'Fast Learner', '快速学习者'),
        'bookworm': ('📚', 'Bookworm', '书虫'),
        'scholar': ('🎓', 'Scholar', '学者'),
        'expert': ('⭐', 'Expert', '专家'),
    }
    
    earned_types = {a['achievement_type'] for a in achievements}
    locked = {k: v for k, v in all_achievement_types.items() if k not in earned_types and not k.startswith('course_complete_')}
    
    if locked:
        cols = st.columns(3)
        for idx, (key, (icon, name, name_zh)) in enumerate(locked.items()):
            with cols[idx % 3]:
                st.markdown(f"🔒 {icon} **{name}**")
                st.caption(name_zh)


def render_progress_tab(user_id: int, lm: LearningManager):
    """Render progress tracking tab in learning dashboard"""
    st.markdown("## 📊 Learning Progress")
    st.caption("Track your learning journey and see what's next")
    
    courses = lm.get_all_courses()
    
    if not courses:
        st.info("No courses available yet. Check back soon!")
        return
    
    # Overall progress summary
    total_courses = len(courses)
    completed_courses = 0
    total_lessons_completed = 0
    total_lessons_available = 0
    total_time_spent = 0
    
    for course in courses:
        progress = lm.get_user_course_progress(user_id, course['id'])
        total_lessons_completed += progress['completed_lessons']
        total_lessons_available += progress['total_lessons']
        total_time_spent += progress['total_time_spent']
        if progress['completion_percentage'] == 100:
            completed_courses += 1
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Courses Completed", f"{completed_courses}/{total_courses}")
    with col2:
        st.metric("Lessons Completed", f"{total_lessons_completed}/{total_lessons_available}")
    with col3:
        overall_percentage = (total_lessons_completed / total_lessons_available * 100) if total_lessons_available > 0 else 0
        st.metric("Overall Progress", f"{overall_percentage:.0f}%")
    with col4:
        hours = total_time_spent / 60
        st.metric("Total Study Time", f"{hours:.1f}h")
    
    st.markdown("---")
    
    # Per-course progress
    st.markdown("### 📖 Course-by-Course Progress")
    
    for course in courses:
        progress = lm.get_user_course_progress(user_id, course['id'])
        lessons = lm.get_course_lessons(course['id'])
        
        with st.expander(f"{'✅' if progress['completion_percentage'] == 100 else '🔄'} {course['title']}", expanded=False):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.progress(progress['completion_percentage'] / 100)
                st.caption(f"{progress['completed_lessons']}/{progress['total_lessons']} lessons • {progress['completion_percentage']:.0f}% complete")
                
                # Show next lesson
                next_lesson = None
                for lesson in lessons:
                    user_progress = lm.get_user_lesson_progress(user_id, lesson['id'])
                    if not user_progress or user_progress['status'] != 'completed':
                        is_unlocked = lm.check_lesson_unlocked(user_id, lesson['id'])
                        if is_unlocked:
                            next_lesson = lesson
                            break
                
                if next_lesson:
                    st.info(f"📍 Next: Lesson {next_lesson['lesson_number']} - {next_lesson['title']}")
                    if st.button(f"Start Lesson {next_lesson['lesson_number']}", key=f"next_{next_lesson['id']}", use_container_width=True):
                        st.session_state.selected_course = course['id']
                        st.session_state.selected_lesson = next_lesson['id']
                        lm.start_lesson(user_id, next_lesson['id'])
                        st.rerun()
                elif progress['completion_percentage'] == 100:
                    st.success("🎉 Course completed! Great job!")
            
            with col2:
                st.metric("Time Spent", f"{progress['total_time_spent']}min")
                st.metric("In Progress", progress['in_progress_lessons'])


def render_course_content(user_id: int, course_id: int):
    """Render individual course content with lessons"""
    lm = LearningManager()
    
    course = lm.get_course_by_id(course_id)
    if not course:
        st.error("Course not found")
        return
    
    # Check if viewing a specific lesson
    if st.session_state.get('selected_lesson'):
        render_lesson_content(user_id, st.session_state.selected_lesson, course_id)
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


def render_lesson_content(user_id: int, lesson_id: int, course_id: int):
    """Render individual lesson content"""
    lm = LearningManager()
    
    lesson = lm.get_lesson_by_id(lesson_id)
    if not lesson:
        st.error("Lesson not found")
        return
    
    # Back button
    if st.button("← Back to Course", use_container_width=True):
        if 'selected_lesson' in st.session_state:
            del st.session_state.selected_lesson
        st.rerun()
    
    # Lesson header
    col1, col2 = st.columns([4, 1])
    with col1:
        st.markdown(f"# Lesson {lesson['lesson_number']}: {lesson['title']}")
        st.caption(lesson['title_zh'])
    with col2:
        if lesson.get('estimated_minutes'):
            st.metric("Duration", f"{lesson['estimated_minutes']}min")
    
    st.markdown("---")
    
    # Lesson content
    user_progress = lm.get_user_lesson_progress(user_id, lesson_id)
    
    # Show content based on user's preferred language (default to English)
    content = lesson.get('content', '')
    if content:
        st.markdown(content)
    
    st.markdown("---")
    
    # Completion section
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if user_progress and user_progress['status'] == 'completed':
            st.success("✅ Lesson Completed!")
            st.caption(f"Completed: {user_progress['completed_at'].strftime('%Y-%m-%d %H:%M')}")
        else:
            if st.button("✅ Mark as Complete", key=f"complete_{lesson_id}", use_container_width=True, type="primary"):
                lm.complete_lesson(user_id, lesson_id)
                st.success("🎉 Lesson completed!")
                st.rerun()
    
    with col2:
        # Navigate to next lesson
        lessons = lm.get_course_lessons(course_id)
        current_index = next((i for i, l in enumerate(lessons) if l['id'] == lesson_id), None)
        
        if current_index is not None and current_index < len(lessons) - 1:
            next_lesson = lessons[current_index + 1]
            is_next_unlocked = lm.check_lesson_unlocked(user_id, next_lesson['id'])
            
            if is_next_unlocked:
                if st.button(f"→ Next Lesson", key=f"next_{lesson_id}", use_container_width=True):
                    st.session_state.selected_lesson = next_lesson['id']
                    lm.start_lesson(user_id, next_lesson['id'])
                    st.rerun()
            else:
                st.button("🔒 Next Locked", disabled=True, use_container_width=True)
    
    with col3:
        if current_index is not None and current_index > 0:
            prev_lesson = lessons[current_index - 1]
            if st.button("← Previous Lesson", key=f"prev_{lesson_id}", use_container_width=True):
                st.session_state.selected_lesson = prev_lesson['id']
                st.rerun()
