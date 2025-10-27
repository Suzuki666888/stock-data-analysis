"""
User authentication and session management.
Simplified authentication system for Streamlit.
"""
import streamlit as st
import hashlib
from typing import Optional, Dict
from utils.database import Database

class AuthManager:
    """Handle user authentication and session management"""
    
    def __init__(self):
        self.db = Database()
        
        # Initialize session state
        if 'user' not in st.session_state:
            st.session_state.user = None
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(self, email: str, password: str, display_name: str = None) -> Optional[Dict]:
        """Create a new user account"""
        try:
            # Create Firebase UID (simplified version - using hashed email)
            firebase_uid = self.hash_password(email)[:50]
            
            # Store hashed password in display_name temporarily (in production, use separate password table)
            hashed_pw = self.hash_password(password)
            
            user = self.db.create_user(firebase_uid, email, hashed_pw)
            return user
        except Exception as e:
            st.error(f"Error creating user: {str(e)}")
            return None
    
    def login(self, email: str, password: str) -> bool:
        """Authenticate user and create session"""
        try:
            firebase_uid = self.hash_password(email)[:50]
            user = self.db.get_user_by_firebase_uid(firebase_uid)
            
            if user and user['display_name'] == self.hash_password(password):
                st.session_state.user = user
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
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login", use_container_width=True)
            
            if submit:
                if auth.login(email, password):
                    st.success("✅ Login successful!")
                    st.rerun()
                else:
                    st.error("❌ Invalid email or password")
    
    with tab2:
        with st.form("signup_form"):
            new_email = st.text_input("Email", key="signup_email")
            new_password = st.text_input("Password", type="password", key="signup_password")
            confirm_password = st.text_input("Confirm Password", type="password")
            submit_signup = st.form_submit_button("Create Account", use_container_width=True)
            
            if submit_signup:
                if new_password != confirm_password:
                    st.error("❌ Passwords do not match")
                elif len(new_password) < 6:
                    st.error("❌ Password must be at least 6 characters")
                else:
                    user = auth.create_user(new_email, new_password)
                    if user:
                        st.success("✅ Account created! Please login.")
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
