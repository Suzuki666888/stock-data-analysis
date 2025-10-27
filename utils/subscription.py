"""
Subscription management system for Deep Quant AI.
Handles subscription tiers, feature access, and payment processing.
"""
import streamlit as st
from typing import Optional, Dict, List
from datetime import datetime, timedelta
from utils.database import Database


class SubscriptionManager:
    """Manage user subscriptions and feature access"""
    
    def __init__(self):
        self.db = Database()
    
    def get_all_plans(self) -> List[Dict]:
        """Get all active subscription plans ordered by display_order"""
        query = """
        SELECT * FROM subscription_plans 
        WHERE is_active = TRUE 
        ORDER BY display_order
        """
        results = self.db.execute_query(query, fetch_all=True)
        return [dict(row) for row in results] if results else []
    
    def get_plan_by_tier(self, tier: str) -> Optional[Dict]:
        """Get subscription plan details by tier name"""
        query = "SELECT * FROM subscription_plans WHERE tier = %s"
        result = self.db.execute_query(query, (tier,), fetch_one=True)
        return dict(result) if result else None
    
    def get_user_subscription(self, user_id: int) -> Optional[Dict]:
        """Get user's current subscription"""
        query = """
        SELECT us.*, sp.name, sp.name_zh, sp.tier, sp.features
        FROM user_subscriptions us
        JOIN subscription_plans sp ON us.plan_id = sp.id
        WHERE us.user_id = %s AND us.status = 'active'
        """
        result = self.db.execute_query(query, (user_id,), fetch_one=True)
        return dict(result) if result else None
    
    def create_free_subscription(self, user_id: int) -> bool:
        """Create a free tier subscription for new user"""
        try:
            free_plan = self.get_plan_by_tier('free')
            if not free_plan:
                return False
            
            query = """
            INSERT INTO user_subscriptions 
            (user_id, plan_id, status, billing_cycle, payment_method, current_period_start, current_period_end)
            VALUES (%s, %s, 'active', 'monthly', 'free', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP + INTERVAL '100 years')
            ON CONFLICT (user_id) DO NOTHING
            """
            self.db.execute_query(query, (user_id, free_plan['id']))
            
            # Update user tier
            self.db.execute_query(
                "UPDATE users SET subscription_tier = 'free' WHERE id = %s",
                (user_id,)
            )
            return True
        except Exception as e:
            st.error(f"Error creating subscription: {str(e)}")
            return False
    
    def upgrade_subscription(self, user_id: int, new_tier: str, billing_cycle: str, payment_method: str) -> bool:
        """Upgrade user to a paid tier"""
        try:
            new_plan = self.get_plan_by_tier(new_tier)
            if not new_plan:
                return False
            
            # Calculate period end based on billing cycle
            period_end = datetime.now() + (timedelta(days=365) if billing_cycle == 'yearly' else timedelta(days=30))
            
            # Update or insert subscription
            query = """
            INSERT INTO user_subscriptions 
            (user_id, plan_id, status, billing_cycle, payment_method, current_period_start, current_period_end)
            VALUES (%s, %s, 'active', %s, %s, CURRENT_TIMESTAMP, %s)
            ON CONFLICT (user_id) DO UPDATE SET
                plan_id = EXCLUDED.plan_id,
                status = EXCLUDED.status,
                billing_cycle = EXCLUDED.billing_cycle,
                payment_method = EXCLUDED.payment_method,
                current_period_start = EXCLUDED.current_period_start,
                current_period_end = EXCLUDED.current_period_end,
                updated_at = CURRENT_TIMESTAMP
            """
            self.db.execute_query(query, (user_id, new_plan['id'], billing_cycle, payment_method, period_end))
            
            # Update user tier
            self.db.execute_query(
                "UPDATE users SET subscription_tier = %s WHERE id = %s",
                (new_tier, user_id)
            )
            
            return True
        except Exception as e:
            st.error(f"Error upgrading subscription: {str(e)}")
            return False
    
    def check_feature_access(self, user_id: int, feature: str) -> bool:
        """Check if user has access to a specific feature"""
        subscription = self.get_user_subscription(user_id)
        if not subscription:
            return False
        
        features = subscription.get('features', {})
        
        # Check if feature exists and is enabled
        if feature in features:
            value = features[feature]
            # Handle boolean features
            if isinstance(value, bool):
                return value
            # Handle limited features (e.g., "3_per_day")
            if isinstance(value, str) and value in ['unlimited', 'all']:
                return True
        
        return False
    
    def get_tier_features_comparison(self) -> Dict[str, List[Dict]]:
        """Get feature comparison across all tiers for pricing page"""
        plans = self.get_all_plans()
        
        feature_list = [
            {'key': 'basic_charts', 'name': 'Basic Charts', 'name_zh': '基础图表'},
            {'key': 'technical_indicators', 'name': 'Technical Indicators', 'name_zh': '技术指标'},
            {'key': 'ai_strategy', 'name': 'AI Strategy Generation', 'name_zh': 'AI策略生成'},
            {'key': 'backtesting', 'name': 'Strategy Backtesting', 'name_zh': '策略回测'},
            {'key': 'multi_stock_screening', 'name': 'Multi-Stock Screening', 'name_zh': '多股票筛选'},
            {'key': 'advanced_indicators', 'name': 'Advanced Indicators', 'name_zh': '高级指标'},
            {'key': 'daily_signals', 'name': 'Daily Trading Signals', 'name_zh': '每日信号'},
            {'key': 'export', 'name': 'Export Reports', 'name_zh': '导出报告'},
            {'key': 'strategy_marketplace', 'name': 'Strategy Marketplace', 'name_zh': '策略市场'},
            {'key': 'real_time_push', 'name': 'Real-time Alerts', 'name_zh': '实时推送'},
            {'key': 'api_access', 'name': 'API Access', 'name_zh': 'API访问'},
            {'key': 'support', 'name': 'Customer Support', 'name_zh': '客户支持'},
        ]
        
        comparison = {
            'plans': plans,
            'features': feature_list
        }
        
        return comparison


def render_pricing_page(user_id: int = None, user_email: str = None):
    """Render the pricing/subscription page"""
    sm = SubscriptionManager()
    plans = sm.get_all_plans()
    
    # Check if payment page should be shown
    if st.session_state.get('selected_plan') and st.session_state.get('selected_billing'):
        from utils.payment import render_payment_page
        render_payment_page(
            plan_tier=st.session_state.selected_plan,
            billing_cycle=st.session_state.selected_billing,
            user_id=user_id,
            user_email=user_email
        )
        return
    
    st.markdown("## 💎 Subscription Plans")
    st.caption("Choose the plan that fits your trading needs")
    
    # Toggle for monthly/yearly
    billing_cycle = st.radio(
        "Billing Cycle",
        options=['monthly', 'yearly'],
        format_func=lambda x: 'Monthly' if x == 'monthly' else 'Yearly (Save 17%)',
        horizontal=True
    )
    
    cols = st.columns(len(plans))
    
    for idx, plan in enumerate(plans):
        with cols[idx]:
            # Plan card
            if plan['tier'] == 'pro':
                st.markdown("### ⭐ " + plan['name'])
                st.caption("**Most Popular**")
            elif plan['tier'] == 'premium':
                st.markdown("### 👑 " + plan['name'])
                st.caption("**Best Value**")
            else:
                st.markdown("### " + plan['name'])
                st.caption(plan['name_zh'])
            
            # Pricing
            price = plan['price_yearly'] if billing_cycle == 'yearly' else plan['price_monthly']
            if price == 0:
                st.markdown("### Free")
            else:
                if billing_cycle == 'yearly':
                    monthly_equiv = price / 12
                    st.markdown(f"### ${monthly_equiv:.2f}/mo")
                    st.caption(f"Billed ${price}/year")
                else:
                    st.markdown(f"### ${price}/mo")
            
            st.markdown("---")
            
            # Features
            features = plan['features']
            
            # AI Generations
            ai_limit = plan['ai_generations_daily']
            if ai_limit > 100000:
                st.markdown("✅ Unlimited AI Strategies")
            else:
                st.markdown(f"✅ {ai_limit} AI Strategies/day")
            
            # Key features
            if features.get('technical_indicators') == 'all':
                st.markdown("✅ All Technical Indicators")
            else:
                st.markdown("⚡ Limited Indicators")
            
            if features.get('multi_stock_screening'):
                st.markdown("✅ Multi-Stock Screening")
            
            if features.get('advanced_indicators'):
                st.markdown("✅ Advanced Indicators")
            
            if features.get('daily_signals'):
                st.markdown("✅ Daily Trading Signals")
            
            if features.get('strategy_marketplace'):
                st.markdown("✅ Strategy Marketplace")
            
            if features.get('real_time_push'):
                st.markdown("✅ Real-time Alerts")
            
            if features.get('api_access'):
                st.markdown("✅ API Access")
            
            # Support level
            support = features.get('support', 'community')
            support_text = {
                'community': '📧 Community Support',
                'email': '📧 Email Support',
                'priority': '🚀 Priority Support'
            }
            st.markdown(support_text.get(support, '📧 Support'))
            
            st.markdown("---")
            
            # CTA Button
            if plan['tier'] == 'free':
                st.button("Current Plan", disabled=True, use_container_width=True, key=f"btn_{plan['tier']}")
            else:
                if st.button(f"Upgrade to {plan['name']}", use_container_width=True, key=f"btn_{plan['tier']}"):
                    st.session_state.selected_plan = plan['tier']
                    st.session_state.selected_billing = billing_cycle
                    st.session_state.show_payment = True
                    st.rerun()


def render_upgrade_prompt(current_tier: str = 'free'):
    """Render upgrade prompt banner"""
    if current_tier != 'free':
        return
    
    st.info("🚀 **Upgrade to Pro** for unlimited AI strategy generation and advanced features!")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    with col2:
        if st.button("View Plans", use_container_width=True):
            st.session_state.show_pricing = True
            st.rerun()
    with col3:
        st.button("Maybe Later", use_container_width=True)
