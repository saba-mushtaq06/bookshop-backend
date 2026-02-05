from celery import Celery
from django.conf import settings
from datetime import timedelta
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookshop.settings')
app = Celery('bookshop', broker='redis://localhost:6379/0')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)
app.conf.beat_schedule = {
    'process_expired_carts': {
        'task': 'bookshop_app.tasks.process_expired_carts',
        'schedule': timedelta(minutes=30),  
    },
}
