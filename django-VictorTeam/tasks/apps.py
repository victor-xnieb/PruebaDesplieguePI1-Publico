from django.apps import AppConfig


class TasksConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tasks'

    def ready(self):
        from tasks.demo_data_bootstrap import register_demo_data_hook

        register_demo_data_hook()
