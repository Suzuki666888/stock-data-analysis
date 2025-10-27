"""
Onboarding and tutorial system for new users.
"""
import streamlit as st
from utils.database import Database
from utils.strategy_templates import get_demo_strategy

class OnboardingManager:
    """Manage user onboarding and tutorial progress"""
    
    def __init__(self, user_id: int):
        self.user_id = user_id
        self.db = Database()
        self.progress = self.db.get_user_progress(user_id)
    
    def is_onboarding_completed(self) -> bool:
        """Check if user has completed onboarding"""
        return self.progress.get('onboarding_completed', False) if self.progress else False
    
    def get_current_step(self) -> int:
        """Get current tutorial step"""
        return self.progress.get('tutorial_step', 0) if self.progress else 0
    
    def complete_step(self, step: int):
        """Mark a tutorial step as complete"""
        self.db.update_tutorial_step(self.user_id, step)
    
    def complete_onboarding(self):
        """Mark onboarding as complete"""
        self.db.update_onboarding_status(self.user_id, True)
        st.balloons()
        st.success("🎉 Congratulations! You've completed the onboarding!")
    
    def render_welcome_screen(self):
        """Render the welcome screen for first-time users"""
        st.markdown("""
        <div style="text-align: center; padding: 2rem;">
            <h1>🚀 Welcome to Deep Quant AI!</h1>
            <p style="font-size: 1.2rem; color: #666;">
                Your journey to quantitative trading mastery starts here
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### 📊 Real-time Data")
            st.write("Access global stock market data and multi-asset support")
        
        with col2:
            st.markdown("### 🤖 AI-Powered")
            st.write("Generate trading strategies using natural language")
        
        with col3:
            st.markdown("### 📈 Backtest & Learn")
            st.write("Test strategies and learn with guided courses")
        
        st.markdown("---")
        
        if st.button("🎯 Start Quick Tutorial", use_container_width=True, type="primary"):
            self.complete_step(1)
            st.rerun()
    
    def render_quick_demo(self):
        """Render quick demo experience"""
        st.markdown("## 🎯 Quick Start Demo")
        st.info("👉 Let's run a simple strategy in 3 easy steps!")
        
        current_step = self.get_current_step()
        
        # Step 1: Select Stock
        if current_step >= 1:
            st.markdown("### Step 1: Select a Stock ✅")
            st.success("We've selected **Apple (AAPL)** for you")
            
            if current_step == 1:
                if st.button("➡️ Next: Choose Strategy", use_container_width=True):
                    self.complete_step(2)
                    st.rerun()
        
        # Step 2: Choose Strategy
        if current_step >= 2:
            st.markdown("### Step 2: Choose a Strategy ✅")
            demo = get_demo_strategy()
            st.success(f"We've loaded: **{demo['name']}**")
            st.caption(demo['description'])
            
            with st.expander("📄 View Strategy Code"):
                st.code(demo['code'], language="python")
            
            if current_step == 2:
                if st.button("➡️ Next: Run Backtest", use_container_width=True):
                    self.complete_step(3)
                    st.rerun()
        
        # Step 3: Run Backtest
        if current_step >= 3:
            st.markdown("### Step 3: Run Backtest ✅")
            
            if current_step == 3:
                if st.button("▶️ Run Demo Backtest", use_container_width=True, type="primary"):
                    # Set session state for demo mode
                    st.session_state.demo_mode = True
                    st.session_state.demo_symbol = "AAPL"
                    st.session_state.demo_strategy = get_demo_strategy()
                    self.complete_step(4)
                    st.rerun()
        
        # Step 4: View Results
        if current_step >= 4:
            st.markdown("### 🎉 Demo Complete!")
            st.success("You've successfully run your first backtest!")
            
            st.markdown("""
            **What's Next?**
            - 📚 Explore more strategy templates
            - 🎓 Start learning with our courses
            - 🤖 Try AI strategy generation
            - 💼 Upgrade to unlock premium features
            """)
            
            if st.button("✨ Complete Onboarding", use_container_width=True):
                self.complete_onboarding()
                st.session_state.demo_mode = False
                st.rerun()
    
    def render_tutorial(self):
        """Render the main tutorial flow"""
        current_step = self.get_current_step()
        
        if current_step == 0:
            self.render_welcome_screen()
        else:
            self.render_quick_demo()


def show_upgrade_prompt(feature_name: str):
    """Show upgrade prompt for locked features"""
    st.warning(f"🔒 **{feature_name}** is a premium feature")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("""
        **Upgrade to unlock:**
        - ✨ Unlimited AI strategy generation
        - 📊 Advanced technical indicators
        - 📱 Real-time signal push notifications
        - 🏪 Access to strategy marketplace
        - 💬 Priority support
        """)
    
    with col2:
        st.markdown("### Pricing")
        st.info("**Pro Plan**\n¥39/month")
        st.success("**Premium**\n¥99/month")
        
        if st.button("🚀 Upgrade Now", use_container_width=True):
            st.session_state.show_payment = True
            st.rerun()


def show_feature_limit_message(feature: str, current: int, limit: int):
    """Show feature usage limit message"""
    if current >= limit:
        st.error(f"⚠️ Daily limit reached ({current}/{limit})")
        show_upgrade_prompt(feature)
        return True
    else:
        remaining = limit - current
        if remaining <= 1:
            st.warning(f"⚠️ Only {remaining} {feature} usage(s) left today")
        return False
