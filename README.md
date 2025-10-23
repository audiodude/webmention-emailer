# Webmention.io Email Notifier

A simple Flask webserver that receives webhook notifications from webmention.io and sends email alerts via Mailgun.

## Features

- Receives POST requests from webmention.io webhooks
- Parses webmention data including source, target, author, and content
- Sends formatted email notifications via Mailgun
- Health check endpoint for monitoring
- Simple JSON API responses

## Setup

### 1. Install Dependencies

This project uses Pipenv for dependency management.

```bash
pipenv install
```

To activate the virtual environment:
```bash
pipenv shell
```

### 2. Configure Environment Variables

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your actual values:

```
MAILGUN_API_KEY=your_mailgun_api_key_here
MAILGUN_DOMAIN=your_mailgun_domain_here
RECIPIENT_EMAIL=your_email@example.com
SENDER_EMAIL=webmention@your_mailgun_domain_here
PORT=5000
FLASK_DEBUG=False
```

#### Getting Mailgun Credentials

1. Sign up at https://www.mailgun.com/
2. Go to Sending > Domain Settings to find your domain
3. Go to Settings > API Keys to find your API key
4. Make sure your domain is verified

### 3. Run the Server

**Development:**
```bash
pipenv run python app.py
```

Or, activate the virtual environment first:
```bash
pipenv shell
python app.py
```

**Production (with gunicorn):**
```bash
pipenv run gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## API Endpoints

### POST /webhook

Receives webmention.io webhook notifications and sends emails.

**Example Request:**
```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "source": "https://example.com/post",
    "target": "https://yoursite.com/article",
    "post": {
      "wm-property": "mention",
      "author": {
        "name": "John Doe",
        "url": "https://example.com"
      },
      "content": {
        "text": "Great article!"
      }
    }
  }'
```

**Response:**
```json
{
  "status": "success",
  "message": "Webmention received and email sent"
}
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

### GET /

Root endpoint with service information.

**Response:**
```json
{
  "service": "Webmention.io Email Notifier",
  "endpoints": {
    "/webhook": "POST - Receive webmention notifications",
    "/health": "GET - Health check"
  }
}
```

## Configuring Webmention.io

1. Go to https://webmention.io/settings
2. Add your webhook URL: `https://your-domain.com/webhook`
3. Save the settings

## Deployment

### Using a Process Manager (systemd)

Create a systemd service file at `/etc/systemd/system/webmention-emailer.service`:

```ini
[Unit]
Description=Webmention Email Notifier
After=network.target

[Service]
User=your_user
WorkingDirectory=/path/to/webmention-emailer
ExecStart=/usr/local/bin/pipenv run gunicorn -w 4 -b 0.0.0.0:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable webmention-emailer
sudo systemctl start webmention-emailer
```

### Using Docker

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Build and run:
```bash
docker build -t webmention-emailer .
docker run -p 5000:5000 --env-file .env webmention-emailer
```

## Security Considerations

- Keep your `.env` file secure and never commit it to version control
- Consider adding webhook signature verification if webmention.io supports it
- Use HTTPS in production
- Consider rate limiting to prevent abuse
- Run behind a reverse proxy (nginx/Apache) in production

## Testing

Test the webhook locally:

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "source": "https://test.com",
    "target": "https://yoursite.com",
    "post": {
      "wm-property": "mention",
      "author": {"name": "Test User"},
      "content": {"text": "Test mention"}
    }
  }'
```

## License

MIT
