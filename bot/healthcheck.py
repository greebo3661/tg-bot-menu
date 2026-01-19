"""
Простой healthcheck сервер для Docker
"""
from aiohttp import web


async def health_check(request):
    """Endpoint для проверки здоровья бота"""
    return web.json_response({"status": "ok"})


def create_health_server(port: int = 8080):
    """Создаёт aiohttp сервер для healthcheck"""
    app = web.Application()
    app.router.add_get('/health', health_check)
    return app, port
