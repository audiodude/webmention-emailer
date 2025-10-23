import os
import requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import json
from datetime import datetime

load_dotenv()

app = Flask(__name__)

# Configuration
MAILGUN_API_KEY = os.getenv('MAILGUN_API_KEY')
MAILGUN_DOMAIN = os.getenv('MAILGUN_DOMAIN')
RECIPIENT_EMAIL = os.getenv('RECIPIENT_EMAIL')
SENDER_EMAIL = os.getenv('SENDER_EMAIL', f'webmention@{MAILGUN_DOMAIN}')

def send_email(subject, body):
    """Send email via Mailgun API"""
    if not all([MAILGUN_API_KEY, MAILGUN_DOMAIN, RECIPIENT_EMAIL]):
        app.logger.error("Missing required email configuration")
        return False

    url = f"https://api.mailgun.net/v3/{MAILGUN_DOMAIN}/messages"

    try:
        response = requests.post(
            url,
            auth=("api", MAILGUN_API_KEY),
            data={
                "from": SENDER_EMAIL,
                "to": RECIPIENT_EMAIL,
                "subject": subject,
                "text": body
            }
        )
        response.raise_for_status()
        app.logger.info(f"Email sent successfully: {response.status_code}")
        return True
    except requests.exceptions.RequestException as e:
        app.logger.error(f"Failed to send email: {e}")
        return False

@app.route('/webhook', methods=['POST'])
def webhook():
    """Handle incoming webmention.io webhook"""
    try:
        # Get the JSON payload
        data = request.get_json()

        if not data:
            return jsonify({"error": "No JSON data received"}), 400

        # Format the webmention data for email
        timestamp = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')

        # Extract key information
        source = data.get('source', 'N/A')
        target = data.get('target', 'N/A')
        post_data = data.get('post', {})

        # Build email subject
        mention_type = post_data.get('wm-property', 'webmention')
        subject = f"New {mention_type} from webmention.io"

        # Build email body
        body = f"""New Webmention Received
======================
Time: {timestamp}
Type: {mention_type}

Source: {source}
Target: {target}

"""

        # Add author information if available
        author = post_data.get('author', {})
        if author:
            body += f"""Author Information:
-------------------
Name: {author.get('name', 'N/A')}
URL: {author.get('url', 'N/A')}
Photo: {author.get('photo', 'N/A')}

"""

        # Add content if available
        content_text = post_data.get('content', {}).get('text', '')
        content_html = post_data.get('content', {}).get('html', '')

        if content_text:
            body += f"""Content:
--------
{content_text}

"""

        # Add full JSON payload
        body += f"""Full Payload:
-------------
{json.dumps(data, indent=2)}
"""

        # Send the email
        email_sent = send_email(subject, body)

        if email_sent:
            app.logger.info(f"Webhook processed successfully from {source}")
            return jsonify({"status": "success", "message": "Webmention received and email sent"}), 200
        else:
            app.logger.error("Failed to send email")
            return jsonify({"status": "error", "message": "Failed to send email"}), 500

    except Exception as e:
        app.logger.error(f"Error processing webhook: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok"}), 200

@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        "service": "Webmention.io Email Notifier",
        "endpoints": {
            "/webhook": "POST - Receive webmention notifications",
            "/health": "GET - Health check"
        }
    }), 200

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
