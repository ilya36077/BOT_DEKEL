# UNA Bot Health Monitor 🏥

Real-time health monitoring dashboard for the UNA Telegram bot system.

## Architecture Overview

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Backend API** | FastAPI + Python | Health checks & metrics API |
| **Frontend Dashboard** | React + Tailwind CSS | Visual status monitoring |
| **Database** | SQLite/PostgreSQL | Historical metrics (optional) |
| **Scheduler** | APScheduler | Periodic deep health checks |

## Features ✨

- **Real-time Monitoring**: Live status of all critical services
- **Service Health Checks**:
  - 🤖 Telegram Bot API connectivity
  - 🛒 AliExpress API status
  - 🧠 OpenRouter (AI) API health
  - 💾 Database connectivity
- **Performance Metrics**: Latency tracking for all services
- **Visual Dashboard**: Clean, responsive web interface
- **Auto-refresh**: Configurable refresh intervals
- **Error Details**: Detailed error messages and diagnostics

## Quick Start 🚀

### 1. Start the Health Monitor API

```bash
# Install dependencies and start API
python start_health_monitor.py
```

The API will be available at: http://localhost:8000

### 2. Start the React Dashboard (Optional)

```bash
cd health-dashboard
npm install
npm start
```

The dashboard will be available at: http://localhost:3000

## API Endpoints 📡

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Overall system health status |
| `/health/{service}` | GET | Specific service health |
| `/metrics` | GET | Performance metrics |
| `/` | GET | API information |

### Example Response

```json
{
  "timestamp": "2025-08-04T15:30:00.000Z",
  "overall_status": "healthy",
  "services": {
    "telegram": {
      "name": "telegram",
      "status": "healthy",
      "latency_ms": 150.5,
      "last_check": "2025-08-04T15:30:00.000Z",
      "details": {
        "bot_username": "una_deals_bot",
        "bot_id": 123456789
      }
    },
    "aliexpress": {
      "name": "aliexpress",
      "status": "healthy",
      "latency_ms": 890.2,
      "last_check": "2025-08-04T15:30:00.000Z"
    }
  }
}
```

## Service Status Types 🚦

- **🟢 Healthy**: Service is operating normally
- **🟡 Degraded**: Service is slow or partially functional
- **🔴 Unhealthy**: Service is down or experiencing errors

## Configuration ⚙️

The health monitor uses the same `.env` configuration as your main bot:

```env
# Required for health checks
TELEGRAM_TOKEN=your_bot_token
OPENROUTER_API_KEY=your_openrouter_key
ALI_APP_KEY=your_aliexpress_key
ALI_APP_SECRET=your_aliexpress_secret
DATABASE_URL=sqlite:///alibot.db
```

## Integration with Existing Bot 🔗

The health monitor runs independently of your main bot and can be used to:

1. **Monitor Production**: Keep track of your bot's health in real-time
2. **Debugging**: Quickly identify which service is causing issues
3. **Performance Tracking**: Monitor API response times
4. **Uptime Monitoring**: Track service availability over time

## Customization 🎨

### Adding New Services

To monitor additional services, extend the `HealthChecker` class in `health_monitor.py`:

```python
async def check_new_service_health(self) -> ServiceHealth:
    start_time = time.time()
    try:
        # Your health check logic here
        return ServiceHealth(
            name="new_service",
            status="healthy",
            latency_ms=(time.time() - start_time) * 1000,
            last_check=datetime.now()
        )
    except Exception as e:
        return ServiceHealth(
            name="new_service",
            status="unhealthy",
            latency_ms=(time.time() - start_time) * 1000,
            last_check=datetime.now(),
            error_message=str(e)
        )
```

### Frontend Customization

The React dashboard uses Tailwind CSS for styling. You can customize:

- Colors and themes in `src/App.js`
- Service card layout in `src/components/ServiceCard.js`
- Refresh intervals and behavior

## Deployment 🚀

### Development
```bash
python start_health_monitor.py
```

### Production with Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY health_monitor.py .
COPY settings.py .
COPY db.py .
COPY ali_client.py .

EXPOSE 8000
CMD ["uvicorn", "health_monitor:app", "--host", "0.0.0.0", "--port", "8000"]
```

### With Docker Compose

Add to your existing `docker-compose.yml`:

```yaml
services:
  health-monitor:
    build: .
    ports:
      - "8000:8000"
    environment:
      - TELEGRAM_TOKEN=${TELEGRAM_TOKEN}
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
      - ALI_APP_KEY=${ALI_APP_KEY}
      - ALI_APP_SECRET=${ALI_APP_SECRET}
    depends_on:
      - db
```

## Monitoring Best Practices 📊

1. **Set up alerts** for when services go unhealthy
2. **Monitor latency trends** to identify performance degradation
3. **Use the API** to integrate with external monitoring tools
4. **Check logs** for detailed error information
5. **Regular health checks** to ensure early problem detection

## Troubleshooting 🔧

### Common Issues

**API not starting:**
- Check if port 8000 is available
- Verify all dependencies are installed
- Check your `.env` file configuration

**Services showing as unhealthy:**
- Verify API credentials in `.env`
- Check network connectivity
- Review error messages in the dashboard

**Frontend not loading:**
- Ensure React dependencies are installed (`npm install`)
- Check if the API is running on port 8000
- Verify proxy configuration in `package.json`

## Support 💬

For issues or questions about the health monitoring system:

1. Check the logs for detailed error messages
2. Verify your configuration matches the examples
3. Test individual API endpoints manually
4. Review the service-specific error messages in the dashboard

---

**Built for UNA Bot** - Keeping your affiliate marketing bot healthy and profitable! 💰