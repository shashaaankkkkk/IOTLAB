import sys
import os
from django.apps import AppConfig

class MonitoringConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'monitoring'

    def ready(self):
        # We only want to run the background thread in the main serving process
        if 'runserver' not in sys.argv and 'daphne' not in sys.argv:
            return
        
        # Django runserver runs two processes: the main one and the auto-reloader one unless --noreload is used
        # The environment variable RUN_MAIN is 'true' in the reloaded process only
        if os.environ.get('RUN_MAIN', None) == 'true' or 'daphne' in sys.argv:
            from .serial_reader_thread import start_serial_reader
            start_serial_reader()
