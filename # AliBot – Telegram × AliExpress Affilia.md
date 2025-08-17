# UNA Bot – Intelligent Telegram × AliExpress Affiliate System 🤖💰

> **Complete affiliate marketing automation** – An advanced Telegram bot that discovers hot deals on AliExpress, generates AI-powered Hebrew promotional content, and distributes to 19 specialized Telegram groups with built-in A/B testing and real-time health monitoring.

---

## 🎯 **System Overview**

UNA Bot is a production-ready affiliate marketing automation system featuring:

- **🛒 Smart Product Discovery** – Automated AliExpress deal hunting across 19 categories
- **🧠 AI-Powered Content** – Dynamic Hebrew promotional messages via OpenRouter API
- **📊 A/B Testing** – Two content variants to maximize click-through rates
- **🏥 Health Monitoring** – Real-time system status dashboard
- **⚡ High Performance** – Async architecture with robust error handling
- **🔧 Production Ready** – Docker support, logging, and monitoring

---

## 🏗️ **Architecture**

### Core Components

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Main Bot** | Python + python-telegram-bot | Telegram commands & user interaction |
| **Product Engine** | AliExpress API | Product discovery & affiliate links |
| **AI Content** | OpenRouter + GPT-4o-mini | Hebrew promotional content generation |
| **Scheduler** | Manual posting system | Controlled deal distribution |
| **Database** | SQLite/PostgreSQL | Product cache & performance tracking |
| **Health Monitor** | FastAPI + React | Real-time system monitoring |

### Target Categories (19 Groups)

```
🏠 Smart Home        📱 Phone Accessories   🎯 Tactical Gear
🐾 Pets & Animals    💪 Fitness & Health    🎁 Gifts & Presents  
🏕️ Outdoor Gear      📚 Study & Education   🧸 Toys & Games
💄 Beauty & Modesty   🎮 Gaming & Tech       🔧 Tools & Hardware
💋 Makeup & Cosmetics 🏢 Office & Home       👔 Men's Clothing
💎 Premium Deals (Hebrew) 🌍 International Deals 🤫 Secret Deals
🎣 Digital & Fishing Gear
```

---

## 🚀 **Quick Start**

### Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| **Python** | ≥ 3.11 | Async bot runtime |
| **Telegram Bot Token** | Latest | Bot communication |
| **AliExpress Affiliate** | API credentials | Product search & links |
| **OpenRouter API** | GPT-4o-mini access | AI content generation |
| **Node.js** | ≥ 16 (optional) | Health dashboard |

### 1. Installation

```bash
# Clone repository
git clone <your-repo-url> una-bot
cd una-bot

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create `.env` file with your credentials:

```env
# ===== Telegram Bot =====
TELEGRAM_TOKEN=your_bot_token_from_botfather

# ===== AliExpress Affiliate =====
ALI_APP_KEY=your_aliexpress_app_key
ALI_APP_SECRET=your_aliexpress_secret
SITE_ID=your_site_id
ADZONE_ID=your_adzone_id

# ===== OpenRouter (AI) =====
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=openai/gpt-4o-mini
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# ===== Database =====
DATABASE_URL=sqlite:///alibot.db

# ===== Telegram Groups (19 categories) =====
GROUP_SMARTHOME=-1001234567890
GROUP_PHONE_ACCESSORIES=-1001234567891
GROUP_TACTICAL=-1001234567892
# ... (add all 19 group IDs)
```

### 3. Launch System

```bash
# Start main bot
python bot.py

# In another terminal - Start health monitor
python start_health_monitor.py

# Optional: Start React dashboard
cd health-dashboard
npm install && npm start
```

---

## 🎮 **Bot Commands**

| Command | Description | Example |
|---------|-------------|---------|
| `/start` | Welcome message & bot info | Basic introduction |
| `/help` | Command reference | All available commands |
| `/categories` | View all 19 categories | Group status overview |
| `/stats` | Performance metrics | A/B test results |
| `/post` | Manual deal posting | Trigger immediate search |
| `/test` | System diagnostics | Health check summary |

---

## 📁 **Project Structure**

```
una-bot/
├── 🤖 Core Bot
│   ├── bot.py              # Main Telegram bot
│   ├── scheduler.py        # Posting automation
│   ├── settings.py         # Configuration management
│   └── db.py              # Database models
│
├── 🛒 Product Engine  
│   ├── ali_client.py       # AliExpress API integration
│   └── copy_ai.py         # AI content generation
│
├── 🏥 Health Monitoring
│   ├── health_monitor.py   # FastAPI health API
│   ├── start_health_monitor.py # Startup script
│   └── health-dashboard/   # React monitoring UI
│       ├── src/
│       │   ├── App.js     # Main dashboard
│       │   └── components/
│       └── package.json
│
├── 🐳 Deployment
│   ├── Dockerfile         # Container definition
│   ├── docker-compose.yml # Multi-service setup
│   └── requirements.txt   # Python dependencies
│
├── 📚 Documentation
│   ├── README.md          # This file
│   ├── HEALTH_MONITOR_README.md # Health system docs
│   └── .env.example       # Configuration template
│
└── 🗄️ Data
    ├── alibot.db          # SQLite database
    └── .gitignore         # Git exclusions
```

---

## 🏥 **Health Monitoring System**

### Real-Time Dashboard

Monitor all system components in real-time:

- **🤖 Telegram Bot** – API connectivity & response times
- **🛒 AliExpress API** – Product search functionality  
- **🧠 OpenRouter API** – AI content generation status
- **💾 Database** – Connection health & performance

### Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| **Health API** | `http://localhost:8000` | System status endpoints |
| **React Dashboard** | `http://localhost:3000` | Visual monitoring interface |
| **API Documentation** | `http://localhost:8000/docs` | Interactive API docs |

### Key Endpoints

```bash
GET /health              # Overall system status
GET /health/telegram     # Telegram bot health
GET /health/aliexpress   # AliExpress API status  
GET /health/openrouter   # OpenRouter API health
GET /metrics            # Performance metrics
```

---

## 📊 **Performance Tracking**

### A/B Testing System

The bot automatically creates two content variants for each product:

- **Variant A**: Urgency/Scarcity focused messaging
- **Variant B**: Value/Benefit focused messaging

### Database Schema

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `products` | Product cache | `ali_id`, `title`, `price`, `discount`, `aff_link` |
| `posts` | A/B test tracking | `product_id`, `variant`, `group_id`, `posted_at` |
| `performance` | Click tracking | `post_id`, `clicks`, `views`, `ctr` |

### Analytics Available

- Click-through rates by variant
- Performance by category
- Optimal posting times
- Revenue tracking

---

## 🐳 **Docker Deployment**

### Single Container

```bash
docker build -t una-bot .
docker run -d --env-file .env una-bot
```

### Full Stack with Docker Compose

```yaml
version: "3.9"
services:
  una-bot:
    build: .
    env_file: .env
    restart: always
    depends_on:
      - db
      
  health-monitor:
    build: .
    command: python start_health_monitor.py
    ports:
      - "8000:8000"
    env_file: .env
    restart: always
    
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: una_bot
      POSTGRES_USER: una
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - db_data:/var/lib/postgresql/data
    restart: always

volumes:
  db_data:
```

```bash
docker-compose up -d  # Launch full system
```

---

## 🔧 **System Requirements**

### Minimum Hardware

- **CPU**: 1 core, 2.0 GHz
- **RAM**: 512 MB
- **Storage**: 1 GB
- **Network**: Stable internet connection

### Recommended Production

- **CPU**: 2+ cores
- **RAM**: 2+ GB  
- **Storage**: 10+ GB SSD
- **Network**: High-speed connection
- **OS**: Ubuntu 20.04+ or Docker

---

## 🛠️ **Development & Customization**

### Adding New Categories

1. Update `settings.py` with new group mappings
2. Add Hebrew translations in `copy_ai.py`
3. Configure AliExpress category IDs in `ali_client.py`
4. Add group ID to `.env` file

### Extending AI Prompts

Modify `copy_ai.py` to customize content generation:

```python
def _generate_variant_a(self, context):
    prompt = f"""
    Your custom Hebrew prompt here...
    Product: {context['title']}
    Price: {context['price']}
    """
```

### Custom Health Checks

Add new services to `health_monitor.py`:

```python
async def check_custom_service_health(self) -> ServiceHealth:
    # Your health check logic
    return ServiceHealth(...)
```

---

## 🔍 **Troubleshooting**

### Common Issues

**Bot not responding:**
- Check Telegram token in `.env`
- Verify bot is admin in target groups
- Review logs for error messages

**No products found:**
- Validate AliExpress API credentials
- Check network connectivity
- Review category mappings

**AI content not generating:**
- Verify OpenRouter API key
- Check model availability
- Review token limits

**Health monitor not starting:**
- Ensure port 8000 is available
- Check FastAPI dependencies
- Verify Python version ≥ 3.11

### Debug Commands

```bash
# Test individual components
python -c "from ali_client import AliExpressClient; print('AliExpress OK')"
python -c "from copy_ai import CopyGenerator; print('AI OK')"
python -c "from health_monitor import health_checker; print('Health OK')"

# Check database
python -c "from db import init_db; init_db(); print('Database OK')"

# Test Telegram connection
python -c "from telegram import Bot; from settings import settings; bot = Bot(settings.TELEGRAM_TOKEN); print(bot.get_me())"
```

---

## 📈 **Performance Optimization**

### Production Tips

1. **Use PostgreSQL** instead of SQLite for better performance
2. **Enable caching** for frequently accessed products
3. **Monitor API limits** to avoid rate limiting
4. **Optimize posting frequency** based on group activity
5. **Regular database cleanup** to maintain performance

### Scaling Considerations

- **Horizontal scaling**: Multiple bot instances with load balancing
- **Database optimization**: Indexing and query optimization  
- **API rate limiting**: Implement backoff strategies
- **Content caching**: Redis for frequently generated content

---

## 🤝 **Contributing**

### Development Setup

```bash
# Fork and clone repository
git clone <your-fork> una-bot-dev
cd una-bot-dev

# Create feature branch
git checkout -b feature/new-functionality

# Install development dependencies
pip install -r requirements.txt
pip install pytest black flake8

# Run tests
pytest tests/

# Format code
black . && flake8 .
```

### Pull Request Process

1. Create feature branch from `main`
2. Add tests for new functionality
3. Update documentation as needed
4. Ensure all tests pass
5. Submit pull request with clear description

---

## 📄 **License & Support**

### License
This project is licensed under the MIT License - see the LICENSE file for details.

### Support Channels

- **Documentation**: This README and health monitor docs
- **Issues**: GitHub Issues for bug reports
- **Discussions**: GitHub Discussions for questions
- **Health Dashboard**: Real-time system status

---

## 🎉 **Success Metrics**

Track your bot's performance:

- **📈 Revenue Growth**: Monitor affiliate commissions
- **🎯 Click-Through Rates**: A/B test optimization
- **⚡ System Uptime**: Health monitoring dashboard
- **📊 Engagement**: Group interaction metrics
- **🚀 Conversion Rates**: Sales attribution tracking

---

**Built for Success** – UNA Bot combines cutting-edge AI, robust monitoring, and proven affiliate marketing strategies to maximize your passive income potential! 💰🚀

*Happy automating and profitable marketing!* 🎯✨

