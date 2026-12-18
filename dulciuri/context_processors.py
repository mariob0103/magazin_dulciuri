from django.conf import settings

# L2.T2.Ex6
def date_firma(request):
    return {'firma': settings.DATE_FIRMA}