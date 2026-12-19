from piccolo.conf.apps import AppConfig

from .tables import User


APP_CONFIG = AppConfig(
    app_name="database",
    migrations_folder_path="database/piccolo_migrations",
    table_classes=[User],
)
