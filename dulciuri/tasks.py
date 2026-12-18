import logging
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
from .models import Utilizator
from django.core.mail import send_mail
from .models import Produs, Stoc_Produs, Oferta
from django.db.models import Sum

logger = logging.getLogger(__name__)


def sterge_utilizatori():
    limita = timezone.now() - timedelta(minutes=settings.VECHIME_CONT)

    utilizatori = Utilizator.objects.filter(
    email_confirmat=False,
    date_joined__lt=limita,
    is_superuser=False,
    is_staff=False
)

    for utilizator in utilizatori:
        username = utilizator.username
        utilizator.delete()
        logger.warning(f"Utilizatorul {username} a fost sters.")
        
def trimite_newsletter():
    limita = timezone.now() - timedelta(
        minutes=settings.VECHIME_NEWSLETTER
    )

    utilizatori = Utilizator.objects.filter(
        date_joined__lt=limita
    ).exclude(email='')

    for utilizator in utilizatori:
        produse = Produs.objects.order_by('?')[:3]

        mesaj = f"Salut {utilizator.username}!\n\n"
        mesaj += "Iti recomandam urmatoarele dulciuri:\n\n"

        for produs in produse:
            mesaj += f"{produs.nume} - {produs.pret} lei\n"

        mesaj += "\nTe asteptam in magazinul nostru!"
        mesaj += f"\nNewsletter generat la {timezone.localtime()}"

        send_mail(
            'Newsletter Magazin Dulciuri',
            mesaj,
            settings.DEFAULT_FROM_EMAIL,
            [utilizator.email]
        )

        logger.warning(
            f"Newsletter trimis catre {utilizator.username}"
        )
        
def verifica_stocuri():
    for produs in Produs.objects.all():
        stoc = Stoc_Produs.objects.filter(
            produs=produs
        ).aggregate(total=Sum('cantitate'))['total'] or 0

        if stoc < settings.STOC_MINIM:
            logger.warning(
                f"Stoc redus: {produs.nume} - {stoc} bucati"
            )

    print("Verificarea stocurilor s-a terminat!")
    
    
def verifica_oferte():
    oferte = Oferta.objects.filter(
        data_final__lt=timezone.now()
    )

    for oferta in oferte:
        logger.warning(
            f"Oferta expirata: {oferta.tip}"
        )

    print("Verificarea ofertelor s-a terminat!")