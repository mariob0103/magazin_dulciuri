from django.apps import AppConfig

class DulciuriConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dulciuri'

    def ready(self):
        from . import signals
        return super().ready()