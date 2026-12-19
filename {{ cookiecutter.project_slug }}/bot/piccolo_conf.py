from piccolo.conf.apps import AppRegistry
from piccolo.engine.postgres import PostgresEngine

from config import Config


DB = PostgresEngine(
    config={
        "database": Config.DATABASE_NAME,
        "user": Config.DATABASE_USER,
        "password": Config.DATABASE_PASSWORD,
        "host": Config.DATABASE_HOST,
        "port": Config.DATABASE_PORT,
    }
)

APP_REGISTRY = AppRegistry(apps=["database.piccolo_app"])
