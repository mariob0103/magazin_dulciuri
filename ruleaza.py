import os
import django
import schedule
import time

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.conf import settings
from dulciuri.tasks import sterge_utilizatori, trimite_newsletter, verifica_oferte, verifica_stocuri


def run_scheduler():
    # schedule.every(settings.INTERVAL_STERGERE).minutes.do(sterge_utilizatori)

    getattr(schedule.every(), settings.ZI_NEWSLETTER).at(
        settings.ORA_NEWSLETTER
    ).do(trimite_newsletter)

    schedule.every(settings.INTERVAL_STOC).minutes.do(
        verifica_stocuri
    )

    getattr(schedule.every(), settings.ZI_VERIFICARE_OFERTE).at(
        settings.ORA_VERIFICARE_OFERTE
    ).do(verifica_oferte)

    print("Scheduler pornit!")

    if settings.TEST_NEWSLETTER:
        trimite_newsletter()

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    try:
        run_scheduler()
    except KeyboardInterrupt:
        print("Scheduler oprit!")