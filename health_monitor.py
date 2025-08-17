#!/usr/bin/env python3
"""
Health Monitor API for UNA Bot
Provides real-time health checks for all critical services
"""

import asyncio
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from collections import deque
import json

import aiohttp
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from telegram import Bot
from telegram.error import TelegramError
from sqlalchemy import text

from settings import settings
from ali_client_official import AliExpressOfficialClient
from db import get_db, init_db

# Configure logging with custom handler for dashboard
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global log storage for dashboard
log_storage = deque(maxlen=1000)  # Keep last 1000 log entries

class DashboardLogHandler(logging.Handler):
    """Custom log handler that stores logs for dashboard display"""
    
    def emit(self, record):
        try:
            log_entry = {
                'timestamp': datetime.fromtimestamp(record.created).isoformat(),
                'level': record.levelname,
                'logger': record.name,
                'message': record.getMessage(),
                'module': getattr(record, 'module', 'unknown'),
                'funcName': getattr(record, 'funcName', 'unknown'),
                'lineno': getattr(record, 'lineno', 0)
            }
            
            # Add exception info if present
            if record.exc_info:
                log_entry['exception'] = self.format(record)
            
                    # Categorize logs for better filtering
        log_entry['category'] = self._categorize_log(record)
        
        # Extract special information from certain log messages
        log_entry.update(self._extract_special_info(record))
            
            log_storage.append(log_entry)
        except Exception:
            pass  # Don't let logging errors break the application
    
    def _categorize_log(self, record):
        """Categorize log entries for better filtering"""
        message = record.getMessage().lower()
        logger_name = record.name.lower()
        
        # Posting-related logs
        posting_keywords = [
            'post', 'פרסום', 'פוסט', 'group', 'קבוצה', 'message sent', 'הודעה נשלחה',
            'posting', 'שליחה', 'telegram group', 'מטיסים', 'דילים', 'מבצע',
            'aliexpress', 'product', 'מוצר', 'deal', 'discount', 'הנחה'
        ]
        
        # Health monitoring logs
        health_keywords = [
            'health', 'בריאות', 'check', 'בדיקה', 'status', 'מצב', 'monitor',
            'connection', 'חיבור', 'api', 'database', 'telegram bot'
        ]
        
        # Scheduler logs
        scheduler_keywords = [
            'scheduler', 'schedule', 'תזמון', 'job', 'משימה', 'interval',
            'automatic', 'אוטומטי', 'cron', 'timer'
        ]
        
        # Special migration errors
        if 'group migrated to supergroup' in message:
            return 'group_migration'
        
        # Error/Warning logs
        if record.levelname in ['ERROR', 'CRITICAL', 'WARNING']:
            if any(keyword in message for keyword in posting_keywords):
                return 'posting_error'
            elif any(keyword in message for keyword in health_keywords):
                return 'health_error'
            else:
                return 'system_error'
        
        # Categorize by content
        if any(keyword in message for keyword in posting_keywords) or 'scheduler' in logger_name:
            return 'posting'
        elif any(keyword in message for keyword in health_keywords) or 'health' in logger_name:
            return 'health'
        elif any(keyword in message for keyword in scheduler_keywords):
            return 'scheduler'
        elif 'bot' in logger_name or 'telegram' in logger_name:
            return 'bot'
        else:
            return 'system'
    
    def _extract_special_info(self, record):
        """Extract special information from log messages"""
        message = record.getMessage()
        special_info = {}
        
        # Extract group migration information
        if 'Group migrated to supergroup' in message:
            import re
            # Extract category and new chat ID
            category_match = re.search(r'Telegram error for (\w+):', message)
            new_id_match = re.search(r'New chat id: (-\d+)', message)
            
            if category_match and new_id_match:
                special_info.update({
                    'migration_category': category_match.group(1),
                    'new_chat_id': new_id_match.group(1),
                    'migration_detected': True
                })
        
        # Extract posting success information
        if 'Message ID:' in message:
            import re
            msg_id_match = re.search(r'Message ID: (\d+)', message)
            if msg_id_match:
                special_info['message_id'] = msg_id_match.group(1)
        
        # Extract category information from posting logs
        if 'קטגוריה' in message or 'category' in message.lower():
            import re
            category_matches = [
                re.search(r'לקטגוריה (\w+)', message),
                re.search(r'category (\w+)', message.lower()),
                re.search(r'בקטגוריה (\w+)', message)
            ]
            for match in category_matches:
                if match:
                    special_info['affected_category'] = match.group(1)
                    break
        
        return special_info

# Add dashboard handler to root logger
dashboard_handler = DashboardLogHandler()
logging.getLogger().addHandler(dashboard_handler)

# Also add to specific loggers we want to monitor
loggers_to_monitor = [
    'health_monitor',
    'bot',
    'scheduler',
    'ali_client_official',
    'copy_ai',
    'telegram',
    'uvicorn'
]

for logger_name in loggers_to_monitor:
    logging.getLogger(logger_name).addHandler(dashboard_handler)

@dataclass
class ServiceHealth:
    """Health status for a service"""
    name: str
    status: str  # "healthy", "degraded", "unhealthy"
    latency_ms: Optional[float]
    last_check: datetime
    error_message: Optional[str] = None
    details: Optional[Dict] = None

class HealthChecker:
    """Centralized health checking for all services"""
    
    def __init__(self):
        self.telegram_bot = Bot(token=settings.TELEGRAM_TOKEN) if settings.TELEGRAM_TOKEN else None
        self.ali_client = AliExpressOfficialClient()
        self.last_results: Dict[str, ServiceHealth] = {}
        
    async def check_telegram_health(self) -> ServiceHealth:
        """Check Telegram Bot API health"""
        logger.info("Starting Telegram health check...")
        start_time = time.time()
        
        try:
            if not self.telegram_bot:
                return ServiceHealth(
                    name="telegram",
                    status="unhealthy",
                    latency_ms=None,
                    last_check=datetime.now(),
                    error_message="Bot token not configured"
                )
            
            # Test bot connectivity
            bot_info = await self.telegram_bot.get_me()
            latency = (time.time() - start_time) * 1000
            logger.info(f"Telegram health check completed successfully in {latency:.2f}ms")
            
            return ServiceHealth(
                name="telegram",
                status="healthy",
                latency_ms=latency,
                last_check=datetime.now(),
                details={
                    "bot_username": bot_info.username,
                    "bot_id": bot_info.id,
                    "can_read_all_group_messages": bot_info.can_read_all_group_messages
                }
            )
            
        except TelegramError as e:
            latency = (time.time() - start_time) * 1000
            logger.error(f"Telegram health check failed: {str(e)}")
            return ServiceHealth(
                name="telegram",
                status="unhealthy",
                latency_ms=latency,
                last_check=datetime.now(),
                error_message=str(e)
            )
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            return ServiceHealth(
                name="telegram",
                status="unhealthy",
                latency_ms=latency,
                last_check=datetime.now(),
                error_message=f"Unexpected error: {str(e)}"
            )
    
    async def check_aliexpress_health(self) -> ServiceHealth:
        """Check AliExpress API health"""
        logger.info("Starting AliExpress health check...")
        start_time = time.time()
        
        try:
            missing_credentials = []
            if not settings.ALI_APP_KEY:
                missing_credentials.append("ALI_APP_KEY")
            if not settings.ALI_APP_SECRET:
                missing_credentials.append("ALI_APP_SECRET")
                
            if missing_credentials:
                return ServiceHealth(
                    name="aliexpress",
                    status="unhealthy",
                    latency_ms=None,
                    last_check=datetime.now(),
                    error_message=f"חסרים פרמטרים ב-.env: {', '.join(missing_credentials)}"
                )
            
            # Test API connection using official SDK
            connection_ok = self.ali_client.test_connection()
            latency = (time.time() - start_time) * 1000
            
            if connection_ok:
                logger.info(f"AliExpress health check completed successfully in {latency:.2f}ms")
            else:
                logger.warning(f"AliExpress health check failed - connection test failed")
            
            if not connection_ok:
                return ServiceHealth(
                    name="aliexpress",
                    status="unhealthy",
                    latency_ms=latency,
                    last_check=datetime.now(),
                    error_message="API connection test failed"
                )
            
            return ServiceHealth(
                name="aliexpress",
                status="healthy",
                latency_ms=latency,
                last_check=datetime.now(),
                details={
                    "connection_test": "passed",
                    "api_key_configured": bool(settings.ALI_APP_KEY),
                    "sdk_version": "official"
                }
            )
            
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            logger.error(f"AliExpress health check failed: {str(e)}")
            return ServiceHealth(
                name="aliexpress",
                status="unhealthy",
                latency_ms=latency,
                last_check=datetime.now(),
                error_message=str(e)
            )
    
    async def check_openrouter_health(self) -> ServiceHealth:
        """Check OpenRouter API health"""
        logger.info("Starting OpenRouter health check...")
        start_time = time.time()
        
        try:
            if not settings.OPENROUTER_API_KEY:
                return ServiceHealth(
                    name="openrouter",
                    status="unhealthy",
                    latency_ms=None,
                    last_check=datetime.now(),
                    error_message="OpenRouter API key not configured"
                )
            
            # Test with a simple API request
            async with aiohttp.ClientSession() as session:
                headers = {
                    'Authorization': f'Bearer {settings.OPENROUTER_API_KEY}',
                    'Content-Type': 'application/json'
                }
                
                # Simple test payload
                payload = {
                    "model": settings.OPENROUTER_MODEL,
                    "messages": [{"role": "user", "content": "Hello"}],
                    "max_tokens": 5
                }
                
                async with session.post(
                    settings.OPENROUTER_BASE_URL + '/chat/completions',
                    json=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    latency = (time.time() - start_time) * 1000
                    
                    if response.status == 200:
                        data = await response.json()
                        logger.info(f"OpenRouter health check completed successfully in {latency:.2f}ms")
                        return ServiceHealth(
                            name="openrouter",
                            status="healthy",
                            latency_ms=latency,
                            last_check=datetime.now(),
                            details={
                                "model": settings.OPENROUTER_MODEL,
                                "api_key_configured": bool(settings.OPENROUTER_API_KEY)
                            }
                        )
                    else:
                        error_text = await response.text()
                        logger.error(f"OpenRouter health check failed: HTTP {response.status}: {error_text}")
                        return ServiceHealth(
                            name="openrouter",
                            status="unhealthy",
                            latency_ms=latency,
                            last_check=datetime.now(),
                            error_message=f"HTTP {response.status}: {error_text}"
                        )
            
        except asyncio.TimeoutError:
            latency = (time.time() - start_time) * 1000
            logger.warning(f"OpenRouter health check timed out after {latency:.2f}ms")
            return ServiceHealth(
                name="openrouter",
                status="degraded",
                latency_ms=latency,
                last_check=datetime.now(),
                error_message="Request timeout"
            )
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            return ServiceHealth(
                name="openrouter",
                status="unhealthy",
                latency_ms=latency,
                last_check=datetime.now(),
                error_message=str(e)
            )
    
    async def check_database_health(self) -> ServiceHealth:
        """Check database connectivity"""
        logger.info("Starting database health check...")
        start_time = time.time()
        
        try:
            # Test database connection using SQLAlchemy session
            db = next(get_db())
            result = db.execute(text("SELECT 1")).fetchone()
            db.close()
            
            latency = (time.time() - start_time) * 1000
            logger.info(f"Database health check completed successfully in {latency:.2f}ms")
            
            return ServiceHealth(
                name="database",
                status="healthy",
                latency_ms=latency,
                last_check=datetime.now(),
                details={
                    "database_url": settings.DATABASE_URL,
                    "connection_test": "passed"
                }
            )
            
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            logger.error(f"Database health check failed: {str(e)}")
            return ServiceHealth(
                name="database",
                status="unhealthy",
                latency_ms=latency,
                last_check=datetime.now(),
                error_message=str(e)
            )
    
    async def check_telegram_groups_health(self) -> ServiceHealth:
        """Check connectivity to all Telegram groups"""
        start_time = time.time()
        
        try:
            connected_groups = []
            failed_groups = []
            
            for group_name, group_id in settings.TELEGRAM_GROUPS.items():
                if not group_id:
                    failed_groups.append(f"{group_name} (לא מוגדר)")
                    continue
                    
                try:
                    # Try to get chat info to test connectivity
                    chat = await self.bot.get_chat(group_id)
                    connected_groups.append(f"{group_name} ({chat.title})")
                except Exception as e:
                    failed_groups.append(f"{group_name} ({str(e)[:50]}...)")
            
            latency = (time.time() - start_time) * 1000
            total_groups = len(settings.TELEGRAM_GROUPS)
            connected_count = len(connected_groups)
            
            if connected_count == total_groups:
                status = "healthy"
                error_message = None
            elif connected_count > 0:
                status = "degraded"
                error_message = f"חלק מהקבוצות לא זמינות: {', '.join(failed_groups)}"
            else:
                status = "unhealthy"
                error_message = f"אין חיבור לקבוצות: {', '.join(failed_groups)}"
            
            return ServiceHealth(
                name="telegram_groups",
                status=status,
                latency_ms=latency,
                last_check=datetime.now(),
                error_message=error_message,
                details={
                    "total_groups": total_groups,
                    "connected_groups": connected_count,
                    "connected_list": connected_groups,
                    "failed_list": failed_groups
                }
            )
            
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            return ServiceHealth(
                name="telegram_groups",
                status="unhealthy",
                latency_ms=latency,
                last_check=datetime.now(),
                error_message=f"שגיאה בבדיקת קבוצות: {str(e)}"
            )
    
    async def check_all_services(self) -> Dict[str, ServiceHealth]:
        """Check all services and return their health status"""
        logger.debug("Starting comprehensive health check for all services")
        
        tasks = [
            self.check_telegram_health(),
            self.check_aliexpress_health(),
            self.check_openrouter_health(),
            self.check_database_health()
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        health_status = {}
        
        for result in results:
            if isinstance(result, ServiceHealth):
                health_status[result.name] = result
                self.last_results[result.name] = result
            elif isinstance(result, Exception):
                logger.error(f"Health check failed: {result}")
        
        # Log summary
        healthy_count = sum(1 for s in health_status.values() if s.status == 'healthy')
        total_count = len(health_status)
        logger.info(f"Health check completed: {healthy_count}/{total_count} services healthy")
        
        return health_status

# Initialize FastAPI app
app = FastAPI(
    title="UNA Bot Health Monitor",
    description="Real-time health monitoring for UNA Telegram Bot services",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize health checker
health_checker = HealthChecker()

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    logger.info("🚀 Health Monitor API starting up...")
    logger.info(f"📊 Monitoring {len(health_checker.last_results)} services")
    logger.info(f"🔧 Dashboard log handler configured - storing last {log_storage.maxlen} entries")
    logger.info("✅ Health Monitor API started successfully")

@app.get("/")
async def root():
    """Root endpoint"""
    return {"service": "UNA Bot Health Monitor", "status": "running"}

@app.get("/health")
async def get_health_status():
    """Get current health status of all services"""
    try:
        health_status = await health_checker.check_all_services()
        
        # Calculate overall system health
        statuses = [service.status for service in health_status.values()]
        if all(status == "healthy" for status in statuses):
            overall_status = "healthy"
        elif any(status == "unhealthy" for status in statuses):
            overall_status = "unhealthy"
        else:
            overall_status = "degraded"
        
        return {
            "timestamp": datetime.now().isoformat(),
            "overall_status": overall_status,
            "services": {name: asdict(service) for name, service in health_status.items()}
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health/{service_name}")
async def get_service_health(service_name: str):
    """Get health status of a specific service"""
    service_methods = {
        "telegram": health_checker.check_telegram_health,
        "aliexpress": health_checker.check_aliexpress_health,
        "openrouter": health_checker.check_openrouter_health,
        "database": health_checker.check_database_health,
        "telegram_groups": health_checker.check_telegram_groups_health
    }
    
    if service_name not in service_methods:
        raise HTTPException(status_code=404, detail=f"Service '{service_name}' not found")
    
    try:
        health_status = await service_methods[service_name]()
        return asdict(health_status)
    except Exception as e:
        logger.error(f"Health check for {service_name} failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics")
async def get_metrics():
    """Get performance metrics for all services"""
    health_status = await health_checker.check_all_services()
    
    metrics = {
        "timestamp": datetime.now().isoformat(),
        "services": {}
    }
    
    for name, service in health_status.items():
        metrics["services"][name] = {
            "status": service.status,
            "latency_ms": service.latency_ms,
            "uptime": service.status == "healthy"
        }
    
    return metrics

@app.get("/logs")
async def get_logs(limit: int = 100, level: str = None, category: str = None):
    """Get recent logs for dashboard display"""
    try:
        # Convert deque to list for easier manipulation
        logs = list(log_storage)
        
        # Filter by log level if specified
        if level:
            level = level.upper()
            logs = [log for log in logs if log['level'] == level]
        
        # Filter by category if specified
        if category:
            logs = [log for log in logs if log.get('category') == category]
        
        # Sort by timestamp (newest first) and limit
        logs.sort(key=lambda x: x['timestamp'], reverse=True)
        logs = logs[:limit]
        
        return {
            'timestamp': datetime.now().isoformat(),
            'total_logs': len(log_storage),
            'filtered_logs': len(logs),
            'logs': logs
        }
        
    except Exception as e:
        logger.error(f"Failed to get logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/logs/levels")
async def get_log_levels():
    """Get available log levels and their counts"""
    try:
        level_counts = {}
        category_counts = {}
        
        for log in log_storage:
            level = log['level']
            level_counts[level] = level_counts.get(level, 0) + 1
            
            category = log.get('category', 'system')
            category_counts[category] = category_counts.get(category, 0) + 1
        
        return {
            'timestamp': datetime.now().isoformat(),
            'total_logs': len(log_storage),
            'levels': level_counts,
            'categories': category_counts
        }
        
    except Exception as e:
        logger.error(f"Failed to get log levels: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/logs/migrations")
async def get_migration_logs():
    """Get group migration logs with suggested fixes"""
    try:
        # Find all migration logs
        migration_logs = []
        for log in log_storage:
            if log.get('category') == 'group_migration' and log.get('migration_detected'):
                migration_logs.append(log)
        
        # Sort by timestamp (newest first)
        migration_logs.sort(key=lambda x: x['timestamp'], reverse=True)
        
        # Extract unique migrations
        unique_migrations = {}
        for log in migration_logs:
            category = log.get('migration_category')
            if category and category not in unique_migrations:
                unique_migrations[category] = {
                    'category': category,
                    'new_chat_id': log.get('new_chat_id'),
                    'timestamp': log['timestamp'],
                    'message': log['message'],
                    'env_variable': f'GROUP_{category.upper()}',
                    'suggested_fix': f'GROUP_{category.upper()}={log.get("new_chat_id")}'
                }
        
        return {
            'timestamp': datetime.now().isoformat(),
            'total_migration_logs': len(migration_logs),
            'unique_migrations': len(unique_migrations),
            'migrations': list(unique_migrations.values())
        }
        
    except Exception as e:
        logger.error(f"Failed to get migration logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/logs/generate-env")
async def generate_env_updates():
    """Generate .env file updates for all detected migrations"""
    try:
        # Get migration data
        migration_response = await get_migration_logs()
        migrations = migration_response['migrations']
        
        if not migrations:
            return {
                'message': 'No group migrations detected',
                'timestamp': datetime.now().isoformat()
            }
        
        # Generate .env content
        env_content = "# ========================================\n"
        env_content += "# AUTOMATIC GROUP ID UPDATES\n"
        env_content += f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        env_content += "# ========================================\n\n"
        env_content += "# Replace these lines in your .env file:\n\n"
        
        for migration in migrations:
            env_content += f"# {migration['category']} migrated on {migration['timestamp'][:10]}\n"
            env_content += f"{migration['suggested_fix']}\n\n"
        
        env_content += "# ========================================\n"
        env_content += f"# Total migrations detected: {len(migrations)}\n"
        env_content += "# Copy the GROUP_* lines above to your .env file\n"
        env_content += "# ========================================"
        
        return {
            'timestamp': datetime.now().isoformat(),
            'migrations_count': len(migrations),
            'env_content': env_content,
            'migrations': migrations
        }
        
    except Exception as e:
        logger.error(f"Failed to generate env updates: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/logs")
async def clear_logs():
    """Clear all stored logs"""
    try:
        log_storage.clear()
        logger.info("Dashboard logs cleared")
        return {
            'message': 'Logs cleared successfully',
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Failed to clear logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "health_monitor:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )