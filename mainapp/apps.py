from django.apps import AppConfig


class MainappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'mainapp'

    def ready(self):
        # Task 18: drop cached live stats / section visibility when content changes.
        from .site_stats import connect_cache_invalidation

        connect_cache_invalidation()
