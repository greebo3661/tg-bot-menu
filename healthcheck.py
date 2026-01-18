"""
Простой HTTP healthcheck для мониторинга
"""
from aiohttp import web
import logging

logger = logging.getLogger(__name__)


async def health_handler(request):
    """Healthcheck endpoint"""
    return web.json_response({"status": "ok", "service": "sales-bot"})


async def create_health_server(host='0.0.0.0', port=8080):
    """Создание HTTP сервера для healthcheck"""
    app = web.Application()
    app.router.add_get('/health', health_handler)
    app.router.add_get('/healthz', health_handler)
    
    runner = web.AppRunner(app)
    await runner.setup()
    
    site = web.TCPSite(runner, host, port)
    await site.start()
    
    logger.info(f"Health check server started on {host}:{port}")
    return runner
