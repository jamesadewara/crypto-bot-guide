from db import init_db
from bot import build_app
from logger import setup_logger

logger = setup_logger(__name__)

def main():
    import asyncio
    asyncio.get_event_loop().run_until_complete(init_db())

    app = build_app()
    logger.info("🚀 Telegram bot starting…")
    app.run_polling()

if __name__ == "__main__":
    main()
