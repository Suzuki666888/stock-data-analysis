"""
Payment processing with Stripe integration.
Handles subscription checkout, webhooks, and payment method management.
"""
import stripe
import os
import logging
from typing import Optional, Dict
from datetime import datetime
from utils.database import Database
from utils.subscription import SubscriptionManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StripePaymentProcessor:
    """Handle Stripe payment processing"""
    
    def __init__(self):
        # Initialize Stripe with secret key
        stripe_key = os.getenv('STRIPE_SECRET_KEY')
        if stripe_key:
            stripe.api_key = stripe_key
        else:
            logger.warning("⚠️ Stripe API key not configured. Please add STRIPE_SECRET_KEY to environment variables.")
        
        self.db = Database()
        self.sm = SubscriptionManager()
    
    def _get_plan_by_stripe_price_id(self, price_id: str) -> Optional[Dict]:
        """Get subscription plan by Stripe price ID"""
        query = """
        SELECT * FROM subscription_plans 
        WHERE stripe_price_id_monthly = %s OR stripe_price_id_yearly = %s
        """
        result = self.db.execute_query(query, (price_id, price_id), fetch_one=True)
        return dict(result) if result else None
    
    def create_checkout_session(
        self, 
        user_id: int, 
        user_email: str,
        plan_tier: str, 
        billing_cycle: str,
        success_url: str,
        cancel_url: str
    ) -> Optional[str]:
        """Create Stripe Checkout Session for subscription"""
        try:
            plan = self.sm.get_plan_by_tier(plan_tier)
            if not plan:
                logger.error("Invalid subscription plan")
                return None
            
            # Get price ID based on billing cycle
            price_id = (
                plan['stripe_price_id_yearly'] 
                if billing_cycle == 'yearly' 
                else plan['stripe_price_id_monthly']
            )
            
            if not price_id:
                logger.error("⚠️ Stripe price ID not configured for this plan. Please set up Stripe products first.")
                return None
            
            # Create checkout session
            session = stripe.checkout.Session.create(
                customer_email=user_email,
                payment_method_types=['card'],
                line_items=[{
                    'price': price_id,
                    'quantity': 1,
                }],
                mode='subscription',
                success_url=success_url,
                cancel_url=cancel_url,
                metadata={
                    'user_id': user_id,
                    'plan_tier': plan_tier,
                    'billing_cycle': billing_cycle,
                }
            )
            
            return session.url
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error creating checkout session: {str(e)}")
            return None
    
    def handle_webhook(self, payload: str, sig_header: str) -> bool:
        """Handle Stripe webhook events"""
        try:
            webhook_secret = os.getenv('STRIPE_WEBHOOK_SECRET')
            if not webhook_secret:
                logger.error("Webhook secret not configured")
                return False
            
            event = stripe.Webhook.construct_event(
                payload, sig_header, webhook_secret
            )
            
            # Handle different event types
            if event['type'] == 'checkout.session.completed':
                session = event['data']['object']
                self._handle_successful_payment(session)
            
            elif event['type'] == 'customer.subscription.updated':
                subscription = event['data']['object']
                self._handle_subscription_update(subscription)
            
            elif event['type'] == 'customer.subscription.deleted':
                subscription = event['data']['object']
                self._handle_subscription_cancellation(subscription)
            
            elif event['type'] == 'invoice.payment_failed':
                invoice = event['data']['object']
                self._handle_payment_failure(invoice)
            
            return True
        except Exception as e:
            logger.error(f"Webhook error: {str(e)}")
            return False
    
    def _handle_successful_payment(self, session: Dict):
        """Handle successful checkout session"""
        try:
            user_id = int(session['metadata']['user_id'])
            plan_tier = session['metadata']['plan_tier']
            billing_cycle = session['metadata']['billing_cycle']
            
            # Get subscription details
            subscription_id = session.get('subscription')
            
            # Upgrade user subscription
            success = self.sm.upgrade_subscription(
                user_id=user_id,
                new_tier=plan_tier,
                billing_cycle=billing_cycle,
                payment_method='stripe'
            )
            
            if success:
                # Update Stripe subscription ID
                self.db.execute_query(
                    """
                    UPDATE user_subscriptions 
                    SET stripe_subscription_id = %s
                    WHERE user_id = %s
                    """,
                    (subscription_id, user_id)
                )
                
                # Update Stripe customer ID in users table
                customer_id = session.get('customer')
                if customer_id:
                    self.db.execute_query(
                        "UPDATE users SET stripe_customer_id = %s WHERE id = %s",
                        (customer_id, user_id)
                    )
                
                # Record transaction
                amount = session.get('amount_total', 0) / 100  # Convert from cents
                self._record_transaction(
                    user_id=user_id,
                    amount=amount,
                    currency='USD',
                    payment_method='stripe',
                    status='completed',
                    transaction_id=session.get('payment_intent')
                )
        except Exception as e:
            logger.error(f"Error handling successful payment: {str(e)}")
    
    def _handle_subscription_update(self, subscription: Dict):
        """Handle subscription update event - sync plan tier and billing cycle from Stripe"""
        try:
            # Find user by Stripe subscription ID
            result = self.db.execute_query(
                "SELECT user_id FROM user_subscriptions WHERE stripe_subscription_id = %s",
                (subscription['id'],),
                fetch_one=True
            )
            
            if not result:
                logger.warning(f"No user found for subscription {subscription['id']}")
                return
            
            user_id = result['user_id']
            
            # Get the subscription item to extract price ID
            items = subscription.get('items', {}).get('data', [])
            if not items:
                logger.error(f"No items in subscription {subscription['id']}")
                return
            
            price_id = items[0].get('price', {}).get('id')
            if not price_id:
                logger.error(f"No price ID in subscription {subscription['id']}")
                return
            
            # Map Stripe price ID to internal plan
            plan = self._get_plan_by_stripe_price_id(price_id)
            if not plan:
                logger.error(f"No plan found for Stripe price ID {price_id}")
                return
            
            # Determine billing cycle from price ID
            if plan['stripe_price_id_yearly'] == price_id:
                billing_cycle = 'yearly'
            else:
                billing_cycle = 'monthly'
            
            # Update subscription period
            current_period_start = datetime.fromtimestamp(subscription.get('current_period_start', 0))
            current_period_end = datetime.fromtimestamp(subscription.get('current_period_end', 0))
            
            # Get cancel_at_period_end flag from Stripe
            cancel_at_period_end = subscription.get('cancel_at_period_end', False)
            
            # Update user_subscriptions with complete sync
            self.db.execute_query(
                """
                UPDATE user_subscriptions 
                SET plan_id = %s,
                    billing_cycle = %s,
                    current_period_start = %s,
                    current_period_end = %s,
                    status = %s,
                    cancel_at_period_end = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = %s
                """,
                (plan['id'], billing_cycle, current_period_start, current_period_end, 
                 subscription.get('status', 'active'), cancel_at_period_end, user_id)
            )
            
            # Update user's subscription tier
            self.db.execute_query(
                "UPDATE users SET subscription_tier = %s WHERE id = %s",
                (plan['tier'], user_id)
            )
            
            logger.info(f"Updated subscription for user {user_id} to {plan['tier']} ({billing_cycle})")
            
        except Exception as e:
            logger.error(f"Error handling subscription update: {str(e)}")
    
    def _handle_subscription_cancellation(self, subscription: Dict):
        """Handle subscription cancellation"""
        try:
            # Find user by Stripe subscription ID
            result = self.db.execute_query(
                "SELECT user_id FROM user_subscriptions WHERE stripe_subscription_id = %s",
                (subscription['id'],),
                fetch_one=True
            )
            
            if result:
                user_id = result['user_id']
                
                # Mark subscription as canceled
                self.db.execute_query(
                    """
                    UPDATE user_subscriptions 
                    SET status = 'canceled', 
                        canceled_at = CURRENT_TIMESTAMP,
                        cancel_at_period_end = TRUE
                    WHERE user_id = %s
                    """,
                    (user_id,)
                )
                
                # Downgrade to free tier at period end
                period_end = datetime.fromtimestamp(subscription.get('current_period_end', 0))
                if datetime.now() >= period_end:
                    self.sm.upgrade_subscription(
                        user_id=user_id,
                        new_tier='free',
                        billing_cycle='monthly',
                        payment_method='free'
                    )
        except Exception as e:
            logger.error(f"Error handling cancellation: {str(e)}")
    
    def _handle_payment_failure(self, invoice: Dict):
        """Handle failed payment"""
        try:
            customer_id = invoice.get('customer')
            
            # Find user by Stripe customer ID
            result = self.db.execute_query(
                "SELECT id, email FROM users WHERE stripe_customer_id = %s",
                (customer_id,),
                fetch_one=True
            )
            
            if result:
                user_id = result['id']
                user_email = result['email']
                
                # Mark subscription as past_due
                self.db.execute_query(
                    """
                    UPDATE user_subscriptions 
                    SET status = 'past_due',
                        updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = %s
                    """,
                    (user_id,)
                )
                
                # Record failed transaction
                amount = invoice.get('amount_due', 0) / 100
                self._record_transaction(
                    user_id=user_id,
                    amount=amount,
                    currency='USD',
                    payment_method='stripe',
                    status='failed',
                    transaction_id=invoice.get('id')
                )
                
                # TODO: Send email notification to user
                print(f"Payment failed for user {user_email}. Amount: ${amount}")
                
                # After 3 failed attempts, downgrade to free tier
                # This would be handled by Stripe's subscription.deleted event
        except Exception as e:
            print(f"Error handling payment failure: {str(e)}")
    
    def _record_transaction(
        self, 
        user_id: int, 
        amount: float, 
        currency: str,
        payment_method: str,
        status: str,
        transaction_id: str = None
    ):
        """Record payment transaction in database"""
        try:
            query = """
            INSERT INTO payment_transactions 
            (user_id, amount, currency, payment_method, status, transaction_id, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
            """
            self.db.execute_query(
                query, 
                (user_id, amount, currency, payment_method, status, transaction_id)
            )
        except Exception as e:
            logger.error(f"Error recording transaction: {str(e)}")


def render_payment_page(plan_tier: str, billing_cycle: str, user_id: int, user_email: str):
    """Render payment checkout page"""
    st.markdown("## 💳 Complete Your Purchase")
    
    sm = SubscriptionManager()
    plan = sm.get_plan_by_tier(plan_tier)
    
    if not plan:
        st.error("Invalid plan selected")
        return
    
    # Plan summary
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"### {plan['name']}")
        st.caption(plan['name_zh'])
        
        # Features summary
        st.markdown("**Included Features:**")
        features = plan['features']
        
        ai_limit = plan['ai_generations_daily']
        if ai_limit > 100000:
            st.markdown("✅ Unlimited AI Strategy Generation")
        else:
            st.markdown(f"✅ {ai_limit} AI Strategies per day")
        
        if features.get('technical_indicators') == 'all':
            st.markdown("✅ All Technical Indicators")
        
        if features.get('multi_stock_screening'):
            st.markdown("✅ Multi-Stock Screening")
        
        if features.get('advanced_indicators'):
            st.markdown("✅ Advanced Indicators")
        
        if features.get('strategy_marketplace'):
            st.markdown("✅ Strategy Marketplace Access")
        
        if features.get('real_time_push'):
            st.markdown("✅ Real-time Trading Alerts")
    
    with col2:
        st.markdown("### Order Summary")
        
        price = plan['price_yearly'] if billing_cycle == 'yearly' else plan['price_monthly']
        
        if billing_cycle == 'yearly':
            monthly_price = plan['price_monthly']
            savings = (monthly_price * 12) - price
            st.markdown(f"**${price:.2f}** /year")
            st.caption(f"Save ${savings:.2f} vs monthly")
        else:
            st.markdown(f"**${price:.2f}** /month")
        
        st.markdown("---")
        st.markdown(f"**Billing:** {billing_cycle.capitalize()}")
        st.markdown(f"**Total:** ${price:.2f}")
    
    st.markdown("---")
    
    # Payment methods
    st.markdown("### Payment Method")
    
    payment_method = st.radio(
        "Choose payment method:",
        options=['stripe', 'wechat', 'alipay'],
        format_func=lambda x: {
            'stripe': '💳 Credit Card (Stripe)',
            'wechat': '💚 WeChat Pay',
            'alipay': '🔵 Alipay'
        }.get(x, x),
        horizontal=True
    )
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("← Back to Plans", use_container_width=True):
            st.session_state.show_payment = True
            if 'selected_plan' in st.session_state:
                del st.session_state.selected_plan
            st.rerun()
    
    with col2:
        if st.button("Proceed to Payment →", type="primary", use_container_width=True):
            if payment_method == 'stripe':
                # Create Stripe checkout session
                processor = StripePaymentProcessor()
                
                # Get current URL for success/cancel redirects
                base_url = os.getenv('REPLIT_DOMAINS', 'http://localhost:5000').split(',')[0]
                if not base_url.startswith('http'):
                    base_url = f'https://{base_url}'
                
                success_url = f"{base_url}/?payment=success"
                cancel_url = f"{base_url}/?payment=canceled"
                
                checkout_url = processor.create_checkout_session(
                    user_id=user_id,
                    user_email=user_email,
                    plan_tier=plan_tier,
                    billing_cycle=billing_cycle,
                    success_url=success_url,
                    cancel_url=cancel_url
                )
                
                if checkout_url:
                    st.markdown(f"[Click here to complete payment]({checkout_url})")
                    st.info("🔄 You will be redirected to Stripe's secure checkout page.")
            
            elif payment_method in ['wechat', 'alipay']:
                st.info(f"💡 {payment_method.upper()} integration coming soon! Please use Credit Card for now.")
