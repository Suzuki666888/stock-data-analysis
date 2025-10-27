"""
Stripe Webhook Endpoint Server
Runs separately from Streamlit app to handle Stripe webhook events.

Usage:
    python webhook_server.py

This server should be deployed alongside the Streamlit app and configured
in your Stripe dashboard as the webhook endpoint URL.
"""
from flask import Flask, request, jsonify
import os
import sys
from utils.payment import StripePaymentProcessor

app = Flask(__name__)

# Initialize payment processor
processor = StripePaymentProcessor()


@app.route('/webhook/stripe', methods=['POST'])
def stripe_webhook():
    """Handle Stripe webhook events"""
    payload = request.data.decode('utf-8')
    sig_header = request.headers.get('Stripe-Signature')
    
    if not sig_header:
        return jsonify({'error': 'Missing Stripe signature'}), 400
    
    # Process webhook
    success = processor.handle_webhook(payload, sig_header)
    
    if success:
        return jsonify({'status': 'success'}), 200
    else:
        return jsonify({'error': 'Webhook processing failed'}), 400


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'stripe-webhook-server',
        'stripe_key_configured': bool(os.getenv('STRIPE_SECRET_KEY')),
        'webhook_secret_configured': bool(os.getenv('STRIPE_WEBHOOK_SECRET'))
    }), 200


@app.route('/', methods=['GET'])
def index():
    """Root endpoint with basic info"""
    return jsonify({
        'service': 'Deep Quant AI - Stripe Webhook Server',
        'version': '1.0.0',
        'endpoints': {
            'webhook': '/webhook/stripe',
            'health': '/health'
        }
    }), 200


if __name__ == '__main__':
    # Check for required environment variables
    if not os.getenv('STRIPE_SECRET_KEY'):
        print("⚠️  WARNING: STRIPE_SECRET_KEY not set")
        print("Please set STRIPE_SECRET_KEY environment variable")
    
    if not os.getenv('STRIPE_WEBHOOK_SECRET'):
        print("⚠️  WARNING: STRIPE_WEBHOOK_SECRET not set")
        print("Please set STRIPE_WEBHOOK_SECRET environment variable")
        print("\nTo get your webhook secret:")
        print("1. Go to Stripe Dashboard > Developers > Webhooks")
        print("2. Add endpoint or select existing endpoint")
        print("3. Click 'Reveal' under 'Signing secret'")
    
    # Run server
    port = int(os.getenv('WEBHOOK_PORT', 5001))
    print(f"\n🚀 Starting Stripe Webhook Server on port {port}")
    print(f"📡 Webhook endpoint: http://localhost:{port}/webhook/stripe")
    print(f"❤️  Health check: http://localhost:{port}/health")
    print("\n⚡ Configure this URL in your Stripe Dashboard:")
    
    # Get public URL if available
    replit_domain = os.getenv('REPLIT_DOMAINS', '').split(',')[0]
    if replit_domain:
        public_url = f"https://{replit_domain}/webhook/stripe"
        print(f"   {public_url}")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    )
