"""
User authentication and session management.
Secure authentication system for Streamlit with proper password hashing.
"""
import streamlit as st
from werkzeug.security import generate_password_hash, check_password_hash
from typing import Optional, Dict
from utils.database import Database
import hashlib

class AuthManager:
    """Handle user authentication and session management"""
    
    def __init__(self):
        self.db = Database()
        
        # Initialize session state
        if 'user' not in st.session_state:
            st.session_state.user = None
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
    
    def _generate_firebase_uid(self, email: str) -> str:
        """Generate a consistent Firebase-like UID from email"""
        return hashlib.sha256(email.encode()).hexdigest()[:50]
    
    def create_user(self, email: str, password: str, display_name: str = None) -> Optional[Dict]:
        """Create a new user account with secure password hashing"""
        try:
            # Generate Firebase UID
            firebase_uid = self._generate_firebase_uid(email)
            
            # Check if user already exists
            existing_user = self.db.get_user_by_firebase_uid(firebase_uid)
            if existing_user:
                return None  # User already exists
            
            # Hash password using werkzeug's secure method (PBKDF2 with salt)
            password_hash = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)
            
            # Create user with password hash
            query = """
            INSERT INTO users (firebase_uid, email, display_name, password_hash, subscription_tier, trial_end_date)
            VALUES (%s, %s, %s, %s, 'free', CURRENT_TIMESTAMP + INTERVAL '7 days')
            RETURNING *
            """
            from datetime import datetime, timedelta
            
            result = self.db.execute_query(
                query, 
                (firebase_uid, email, display_name, password_hash),
                fetch_one=True
            )
            
            # Create user progress record and free subscription
            if result:
                self.db.execute_query(
                    "INSERT INTO user_progress (user_id) VALUES (%s) ON CONFLICT DO NOTHING",
                    (result['id'],)
                )
                
                # Create free subscription
                from utils.subscription import SubscriptionManager
                sm = SubscriptionManager()
                sm.create_free_subscription(result['id'])
            
            return dict(result) if result else None
        except Exception as e:
            st.error(f"Error creating user: {str(e)}")
            return None
    
    def login(self, email: str, password: str) -> bool:
        """Authenticate user with secure password verification"""
        try:
            firebase_uid = self._generate_firebase_uid(email)
            user = self.db.get_user_by_firebase_uid(firebase_uid)
            
            if user and user.get('password_hash'):
                # Use werkzeug's secure password verification
                if check_password_hash(user['password_hash'], password):
                    # Don't store password hash in session
                    user_session = {k: v for k, v in user.items() if k != 'password_hash'}
                    st.session_state.user = user_session
                    st.session_state.authenticated = True
                    
                    # Update last login
                    self.db.execute_query(
                        "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = %s",
                        (user['id'],)
                    )
                    
                    return True
            return False
        except Exception as e:
            st.error(f"Login error: {str(e)}")
            return False
    
    def logout(self):
        """Clear user session"""
        st.session_state.user = None
        st.session_state.authenticated = False
        st.rerun()
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return st.session_state.get('authenticated', False)
    
    def get_current_user(self) -> Optional[Dict]:
        """Get current authenticated user"""
        return st.session_state.get('user')
    
    def get_user_id(self) -> Optional[int]:
        """Get current user ID"""
        user = self.get_current_user()
        return user['id'] if user else None
    
    def get_user_tier(self) -> str:
        """Get current user's subscription tier"""
        user_id = self.get_user_id()
        if not user_id:
            return 'free'
        return self.db.get_user_tier(user_id)
    
    def check_feature_access(self, feature: str) -> bool:
        """Check if user has access to a feature based on their tier"""
        tier = self.get_user_tier()
        
        feature_tiers = {
            'unlimited_ai': ['pro', 'premium'],
            'advanced_indicators': ['pro', 'premium'],
            'daily_signals': ['pro', 'premium'],
            'strategy_marketplace': ['premium'],
            'real_time_push': ['premium'],
            'priority_support': ['premium'],
        }
        
        allowed_tiers = feature_tiers.get(feature, [])
        return tier in allowed_tiers
    
    def get_ai_usage_limit(self) -> int:
        """Get AI usage daily limit based on tier"""
        tier = self.get_user_tier()
        limits = {
            'free': 3,
            'pro': 999999,  # Unlimited
            'premium': 999999  # Unlimited
        }
        return limits.get(tier, 3)
    
    def check_ai_usage(self) -> tuple[bool, int, int]:
        """Check if user can use AI features. Returns (can_use, current_count, limit)"""
        user_id = self.get_user_id()
        if not user_id:
            return (False, 0, 0)
        
        current_count = self.db.get_ai_usage_count(user_id)
        limit = self.get_ai_usage_limit()
        
        return (current_count < limit, current_count, limit)
    
    def increment_ai_usage(self) -> int:
        """Increment AI usage count and return new count"""
        user_id = self.get_user_id()
        if not user_id:
            return 0
        return self.db.increment_ai_usage(user_id)


def render_login_page():
    """Render login/signup page"""
    auth = AuthManager()
    
    st.markdown("## 🔐 Welcome to Deep Quant AI")
    st.caption("Your Intelligent Quantitative Analysis Platform")
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="your.email@example.com")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login", use_container_width=True)
            
            if submit:
                if not email or not password:
                    st.error("❌ Please enter both email and password")
                elif auth.login(email, password):
                    st.success("✅ Login successful!")
                    st.rerun()
                else:
                    st.error("❌ Invalid email or password")
    
    with tab2:
        with st.form("signup_form"):
            new_email = st.text_input("Email", key="signup_email", placeholder="your.email@example.com")
            display_name = st.text_input("Display Name (Optional)", placeholder="e.g., John Doe")
            new_password = st.text_input("Password", type="password", key="signup_password")
            confirm_password = st.text_input("Confirm Password", type="password")
            
            st.caption("Password must be at least 6 characters")
            
            submit_signup = st.form_submit_button("Create Account", use_container_width=True)
            
            if submit_signup:
                if not new_email or not new_password:
                    st.error("❌ Email and password are required")
                elif new_password != confirm_password:
                    st.error("❌ Passwords do not match")
                elif len(new_password) < 6:
                    st.error("❌ Password must be at least 6 characters")
                else:
                    user = auth.create_user(new_email, new_password, display_name if display_name else None)
                    if user:
                        st.success("✅ Account created successfully! Please login.")
                        st.balloons()
                    else:
                        st.error("❌ Email already exists or error creating account")


def require_auth(func):
    """Decorator to require authentication for a function"""
    def wrapper(*args, **kwargs):
        auth = AuthManager()
        if not auth.is_authenticated():
            render_login_page()
            st.stop()
        return func(*args, **kwargs)
    return wrapper
