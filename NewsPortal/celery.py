import os
from celery import Celery
from celery.schedules import schedule

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NewsPortal.settings')

app = Celery('NewsPortal')
app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()
app.conf.update(
    CELERY_TIMEZONE='UTC',
)

app.conf.beat_schedule = {
    'post-delete-evry-day': {
        'task':'news.taks.post.rejected_delete',
        'schedule':'10',
        'args':()
    }

}