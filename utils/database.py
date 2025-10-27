"""
Database utility functions for user management and subscription handling.
"""
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any

class Database:
    """Database connection and operations handler"""
    
    def __init__(self):
        self.connection_string = os.environ.get('DATABASE_URL')
        
    def get_connection(self):
        """Get database connection"""
        return psycopg2.connect(self.connection_string)
    
    def execute_query(self, query: str, params: tuple = None, fetch_one=False, fetch_all=False):
        """Execute a SQL query with parameters"""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                
                if fetch_one:
                    result = cursor.fetchone()
                elif fetch_all:
                    result = cursor.fetchall()
                else:
                    result = None
                    
                conn.commit()
                return result
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    # User Management
    def create_user(self, firebase_uid: str, email: str, display_name: str = None) -> Dict:
        """Create a new user"""
        query = """
        INSERT INTO users (firebase_uid, email, display_name, subscription_tier, trial_end_date)
        VALUES (%s, %s, %s, 'free', %s)
        ON CONFLICT (firebase_uid) DO UPDATE 
        SET last_login = CURRENT_TIMESTAMP
        RETURNING *
        """
        trial_end = datetime.now() + timedelta(days=7)
        result = self.execute_query(query, (firebase_uid, email, display_name, trial_end), fetch_one=True)
        
        # Create user progress record
        if result:
            self.execute_query(
                "INSERT INTO user_progress (user_id) VALUES (%s) ON CONFLICT DO NOTHING",
                (result['id'],)
            )
        
        return dict(result) if result else None
    
    def get_user_by_firebase_uid(self, firebase_uid: str) -> Optional[Dict]:
        """Get user by Firebase UID"""
        query = "SELECT * FROM users WHERE firebase_uid = %s"
        result = self.execute_query(query, (firebase_uid,), fetch_one=True)
        return dict(result) if result else None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        query = "SELECT * FROM users WHERE id = %s"
        result = self.execute_query(query, (user_id,), fetch_one=True)
        return dict(result) if result else None
    
    def update_user_subscription(self, user_id: int, tier: str, stripe_customer_id: str = None, 
                                 subscription_end_date: datetime = None):
        """Update user subscription"""
        query = """
        UPDATE users 
        SET subscription_tier = %s, 
            stripe_customer_id = %s,
            subscription_start_date = CURRENT_TIMESTAMP,
            subscription_end_date = %s,
            subscription_status = 'active',
            updated_at = CURRENT_TIMESTAMP
        WHERE id = %s
        """
        self.execute_query(query, (tier, stripe_customer_id, subscription_end_date, user_id))
    
    def check_subscription_active(self, user_id: int) -> bool:
        """Check if user has active subscription or trial"""
        user = self.get_user_by_id(user_id)
        if not user:
            return False
        
        now = datetime.now()
        
        # Check trial
        if user.get('trial_end_date') and user['trial_end_date'] > now:
            return True
        
        # Check subscription
        if user.get('subscription_status') == 'active' and user.get('subscription_end_date'):
            return user['subscription_end_date'] > now
        
        return False
    
    def get_user_tier(self, user_id: int) -> str:
        """Get user's subscription tier"""
        user = self.get_user_by_id(user_id)
        if not user:
            return 'free'
        
        # Check if trial or subscription is active
        if self.check_subscription_active(user_id):
            return user.get('subscription_tier', 'free')
        
        return 'free'
    
    # User Progress Management
    def get_user_progress(self, user_id: int) -> Optional[Dict]:
        """Get user progress"""
        query = "SELECT * FROM user_progress WHERE user_id = %s"
        result = self.execute_query(query, (user_id,), fetch_one=True)
        return dict(result) if result else None
    
    def update_onboarding_status(self, user_id: int, completed: bool = True):
        """Update onboarding completion status"""
        query = """
        UPDATE user_progress 
        SET onboarding_completed = %s, updated_at = CURRENT_TIMESTAMP
        WHERE user_id = %s
        """
        self.execute_query(query, (completed, user_id))
    
    def update_tutorial_step(self, user_id: int, step: int):
        """Update tutorial step"""
        query = """
        UPDATE user_progress 
        SET tutorial_step = %s, updated_at = CURRENT_TIMESTAMP
        WHERE user_id = %s
        """
        self.execute_query(query, (step, user_id))
    
    def add_completed_lesson(self, user_id: int, lesson_id: str):
        """Add completed lesson"""
        query = """
        UPDATE user_progress 
        SET completed_lessons = array_append(completed_lessons, %s),
            updated_at = CURRENT_TIMESTAMP
        WHERE user_id = %s AND NOT (%s = ANY(completed_lessons))
        """
        self.execute_query(query, (lesson_id, user_id, lesson_id))
    
    def add_earned_badge(self, user_id: int, badge_id: str):
        """Add earned badge"""
        query = """
        UPDATE user_progress 
        SET earned_badges = array_append(earned_badges, %s),
            updated_at = CURRENT_TIMESTAMP
        WHERE user_id = %s AND NOT (%s = ANY(earned_badges))
        """
        self.execute_query(query, (badge_id, user_id, badge_id))
    
    def increment_ai_usage(self, user_id: int) -> int:
        """Increment AI usage count and return current count"""
        # Reset count if it's a new day
        query = """
        UPDATE user_progress 
        SET ai_usage_count = CASE 
            WHEN ai_usage_reset_date < CURRENT_DATE THEN 1
            ELSE ai_usage_count + 1
        END,
        ai_usage_reset_date = CURRENT_DATE,
        updated_at = CURRENT_TIMESTAMP
        WHERE user_id = %s
        RETURNING ai_usage_count
        """
        result = self.execute_query(query, (user_id,), fetch_one=True)
        return result['ai_usage_count'] if result else 0
    
    def get_ai_usage_count(self, user_id: int) -> int:
        """Get current AI usage count"""
        progress = self.get_user_progress(user_id)
        if not progress:
            return 0
        
        # Reset if different day
        from datetime import date
        if progress.get('ai_usage_reset_date') != date.today():
            self.execute_query(
                "UPDATE user_progress SET ai_usage_count = 0, ai_usage_reset_date = CURRENT_DATE WHERE user_id = %s",
                (user_id,)
            )
            return 0
        
        return progress.get('ai_usage_count', 0)
    
    # Strategy Templates
    def create_strategy_template(self, name: str, description: str, strategy_code: str,
                                 difficulty_level: str = 'beginner', category: str = 'general',
                                 is_premium: bool = False, price: float = 0.00,
                                 created_by: int = None) -> Dict:
        """Create a new strategy template"""
        query = """
        INSERT INTO strategy_templates (name, description, strategy_code, difficulty_level, 
                                       category, is_premium, price, created_by)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING *
        """
        result = self.execute_query(
            query, 
            (name, description, strategy_code, difficulty_level, category, is_premium, price, created_by),
            fetch_one=True
        )
        return dict(result) if result else None
    
    def get_strategy_templates(self, include_premium: bool = False, category: str = None) -> List[Dict]:
        """Get strategy templates"""
        query = "SELECT * FROM strategy_templates WHERE 1=1"
        params = []
        
        if not include_premium:
            query += " AND is_premium = FALSE"
        
        if category:
            query += " AND category = %s"
            params.append(category)
        
        query += " ORDER BY difficulty_level, created_at DESC"
        
        results = self.execute_query(query, tuple(params) if params else None, fetch_all=True)
        return [dict(r) for r in results] if results else []
    
    def get_strategy_template_by_id(self, template_id: int) -> Optional[Dict]:
        """Get strategy template by ID"""
        query = "SELECT * FROM strategy_templates WHERE id = %s"
        result = self.execute_query(query, (template_id,), fetch_one=True)
        return dict(result) if result else None
    
    def increment_strategy_usage(self, template_id: int):
        """Increment strategy template usage count"""
        query = "UPDATE strategy_templates SET usage_count = usage_count + 1 WHERE id = %s"
        self.execute_query(query, (template_id,))
    
    # Payment Transactions
    def create_payment_transaction(self, user_id: int, stripe_payment_id: str, amount: float,
                                   currency: str = 'CNY', payment_method: str = 'stripe',
                                   status: str = 'completed', description: str = None):
        """Create payment transaction record"""
        query = """
        INSERT INTO payment_transactions (user_id, stripe_payment_id, amount, currency, 
                                         payment_method, status, description)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING *
        """
        result = self.execute_query(
            query,
            (user_id, stripe_payment_id, amount, currency, payment_method, status, description),
            fetch_one=True
        )
        return dict(result) if result else None
    
    def get_user_transactions(self, user_id: int) -> List[Dict]:
        """Get user's payment transactions"""
        query = """
        SELECT * FROM payment_transactions 
        WHERE user_id = %s 
        ORDER BY created_at DESC
        """
        results = self.execute_query(query, (user_id,), fetch_all=True)
        return [dict(r) for r in results] if results else []
