from django.http import HttpResponse, request
from datetime import datetime
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Produs, Brand, Categorie, Oferta, Eveniment,Utilizator,Profil
from django.shortcuts import render,redirect
from django.contrib import messages
from collections import Counter
from urllib.parse import urlsplit
from django.core.mail import send_mail
#necesare lab6,7
from django.utils.crypto import get_random_string
from django.utils import timezone
from .forms import FormularInregistrare
from django.db import transaction
from django.template.loader import render_to_string
from django.conf import settings
from email.mime.image import MIMEImage
from django.core.mail import EmailMultiAlternatives
from django.shortcuts import get_object_or_404
from django.contrib.auth import login, logout
from .forms import FormularAutentificare
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .forms import FormularEditareProfil



zile = [
    "Luni", "Marti", "Miercuri", "Joi", "Vineri", "Sambata", "Duminica"
]
luni = [
    "Ianuarie", "Februarie", "Martie", "Aprilie", "Mai","Iunie", "Iulie","August", "Septembrie", "Octombrie","Noiembrie", "Decembrie"
]

#l1.4
# def get_ip(request):
#     req_headers = request.META
#     str_lista_ip = request.META.get('HTTP_X_FORWARDED_FOR')
#     if str_lista_ip:
#         return str_lista_ip.split(',')[-1].strip()
#     else:
#         return request.META.get('REMOTE_ADDR')

class Accesare:
    ultimul_id = 0
    def __init__(self, ip_client, url, parametri=None):
        Accesare.ultimul_id += 1
        self.id = Accesare.ultimul_id
        self.ip_client = ip_client
        self.url1 = url
        self.parametri = parametri if parametri is not None else {}
        self.data = datetime.now()
    #l1.5
    def lista_parametri(self):
        lista = []
        for cheie, valoare in self.parametri.items():
            if valoare == "":
                valoare = None
            lista.append((cheie,valoare))
        return lista  
    #l1.6
    def url(self):
        return self.url1

    def string_url(self):
        return self.url()

    def pagina(self):
    # return '/' + self.url1.split('/')[-1]
        return urlsplit(self.url1).path
    #l1.7, 1.10
    def calculeaza_data(self, format="%A, %d %B %Y, %H:%M:%S", parametru =''):
        acum = self.data
        if parametru == 'zi':
            format = "%A, %d %B %Y"
        elif parametru == 'timp':
            format = "%H:%M:%S"
        format = format.replace("%A", zile[acum.weekday()])
        format = format.replace("%B", luni[acum.month - 1])
        # return acum.strftime(format)
        return(f"""
            <section>
                <p>Data si ora {acum.strftime(format)}</p>
            </section>
        """
        )
    #l1.9
    def __str__(self):
        return (
            f"ID: {self.id}, IP: {self.ip_client}, "
            f"url: {self.string_url()}, pagina: {self.pagina()}, "
            f"lista_parametri: {self.lista_parametri()}, "
            f"data: {self.calculeaza_data()}"
        )

def index(request): #l1.2
    if request.user.has_perm('dulciuri.delete_oferta'):
        mesaj_permisiune = "Utilizatorul are permisiunea de a sterge oferte."
    else:
        mesaj_permisiune = "Utilizatorul nu are permisiunea de a sterge oferte."

    #trimite_email()

    # accesare = Accesare(
    #     request.ip_client,
    #     request.build_absolute_uri(),
    #     request.GET.dict()
    # )
    # print(accesare.id)

    context = {'mesaj_permisiune': mesaj_permisiune}
    return render(request, 'dulciuri/index.html', context)
def afis_produse(request):
    nrPagina=request.GET.get("pagina", 1)
    # veti trata situatia in care nu e dat un numar intreg
    produse = Produs.objects.all().order_by('id_produs')
    paginator = Paginator(produse, 5) # 5 produse pe pagina
    mesajEroare=None
    try:
        obPagina = paginator.page(nrPagina)
    except EmptyPage:
        #pentru testare caut pagina3 din url
        messages.warning(request, "Pagina solicitata nu exista. Se afiseaza ultima pagina.")
        obPagina=None
        mesajEroare = "Nu mai sunt produse"
    messages.debug(request, f"Numar total de produse: {paginator.count}")
    return render(request, 'dulciuri/produse.html',
        {
            'pagina': obPagina,
            'eroare': mesajEroare
        }
    )


# L1.2, L1.3, L1.4, L1.10, L2.T2.Ex7
def info(request):
    accesare = request.accesare

    data_formatata1 = request.GET.get("data", "")
    data_final = accesare.calculeaza_data(parametru=data_formatata1)

    # L1.2, L1.3 - implementarea initiala
    # html = f"""
    # <!DOCTYPE html>
    # <html lang="ro">
    # <head>
    #     <meta charset="UTF-8">
    #     <title>Informatii despre server</title>
    # </head>
    # <body>
    #     <h1>Informatii despre server</h1>
    #     <h2>Data si ora</h2>
    #     {data_final}
    # </body>
    # </html>
    # """
    # return HttpResponse(html)

    return render(request, 'dulciuri/info.html',
                {'data_final': data_final})

def afisare(request):
    messages.debug(request, "DEBUG: Verificăm funcționarea paginii.")
    messages.info(request, "Bine ai venit în magazinul de dulciuri!")
    messages.success(request, "Pagina a fost încărcată cu succes!")
    messages.warning(request, "Atenție! Unele produse pot fi indisponibile.")
    messages.error(request, "Exemplu de mesaj de eroare.")

    return render(request, 'dulciuri/mesaje.html')

#L2.1.1 folosita apoi in fiecare pagina
accesari = []
# urmatorul_id = 1

def inregistreaza_accesare(request):
    accesare = Accesare(
        request.ip_client,
        request.build_absolute_uri(),
        request.GET.dict()
    )
    request.accesare = accesare

    accesari.append({
        "id": accesare.id,
        "url": accesare.url(),
        "ip_client": accesare.ip_client,
        "parametri": dict(request.GET.lists()),
        "data": accesare.data
    })

    print(accesare)
# L2.T1 + L2.T2.Ex7
def log(request):
    lista = accesari
    mesaj = ""

    # L2.1.1 - ultimele accesari
    ultimele = request.GET.get("ultimele")

    if ultimele is not None:
        try:
            n = int(ultimele)

            if n < 0:
                # return HttpResponse("Eroare: ultimele trebuie sa fie un numar natural.")
                return render(request, 'dulciuri/log.html',
                            {'mesaj': 'Ultimele trebuie sa fie un numar natural.'})

            lista = accesari[-n:] if n > 0 else []

            if n > len(accesari):
                mesaj = f"Exista doar {len(accesari)} accesari fata de {n} accesari cerute"

        except ValueError:
            # return HttpResponse("Eroare: parametrul ultimele trebuie sa fie un numar intreg.")
            return render(request, 'dulciuri/log.html',
                        {'mesaj': 'Ultimele trebuie sa fie un numar intreg.'})

    # L2.1.2 - iduri si dubluri
    iduri = request.GET.getlist("iduri")

    if iduri:
        lista = []
        dubluri = request.GET.get("dubluri", "false").lower() == "true"
        iduri_vazute = set()

        for grup in iduri:
            for valoare in grup.split(","):
                try:
                    id_cautat = int(valoare.strip())
                except ValueError:
                    # return HttpResponse("Eroare: ID-urile trebuie sa fie numere intregi.")
                    return render(request, 'dulciuri/log.html',
                                {'mesaj': 'ID-urile trebuie sa fie numere intregi.'})

                if not dubluri and id_cautat in iduri_vazute:
                    continue

                iduri_vazute.add(id_cautat)

                for accesare in accesari:
                    if accesare["id"] == id_cautat:
                        lista.append(accesare)
                        break

    afiseaza_numar = request.GET.get("accesari") == "nr"

    # Afisarea initiala in HTML - mutata in log.html
    # html = "<h1>Istoric accesari</h1><ul>"
    # for accesare in lista:
    #     html += (
    #         f"<li>ID: {accesare['id']} - "
    #         f"URL: {accesare['url']} - "
    #         f"Data: {accesare['data']}</li>"
    #     )
    # html += "</ul>"
    # if mesaj:
    #     html += f"<p>{mesaj}</p>"
    # if afiseaza_numar:
    #     html += f"<h2>Numar accesari</h2><p>{len(accesari)}</p>"

    # L2.1.3 - detalii si parametri
    afiseaza_detalii = request.GET.get("accesari") == "detalii"
    parametri = request.GET

    # if request.GET.get("accesari") == "detalii":
    #     html += "<h2>Data si ora accesarilor</h2><ul>"
    #     for accesare in accesari:
    #         html += f"<li>{accesare['data']}</li>"
    #     html += "</ul>"

    # html += "<h2>Parametri</h2>"
    # html += f"<p>Numar parametri: {len(parametri)}</p>"
    # html += "<ul>"
    # for nume in parametri:
    #     html += f"<li>{nume}</li>"
    # html += "</ul>"

    # L2.1.4 - tabel
    tabel = request.GET.get("tabel")
    coloane = []
    randuri = []

    if tabel is not None:
        coloane_valide = ["id", "url", "ip_client", "parametri", "data"]

        if tabel == "tot":
            coloane = coloane_valide
        else:
            coloane = tabel.split(",")

        for coloana in coloane:
            if coloana not in coloane_valide:
                # return HttpResponse(f"Eroare: coloana {coloana} nu exista.")
                return render(request, 'dulciuri/log.html',
                            {'mesaj': f"Coloana {coloana} nu exista."})

        # Generarea initiala a tabelului HTML
        # html += "<h2>Tabel accesari</h2>"
        # html += "<table border='1'>"
        # html += "<tr>"
        # for coloana in coloane:
        #     html += f"<th>{coloana}</th>"
        # html += "</tr>"

        # for accesare in lista:
        #     html += "<tr>"
        #     for coloana in coloane:
        #         html += f"<td>{accesare[coloana]}</td>"
        #     html += "</tr>"
        # html += "</table>"

        # Pregatirea randurilor pentru template
        for accesare in lista:
            randuri.append([accesare[coloana] for coloana in coloane])

    # L2.1.5 - pagini cele mai si cel mai putin accesate
    numarari = Counter({
        "/": 0,
        "/info": 0,
        "/log": 0,
        "/istoric": 0,
        "/despre": 0,
        "/produse": 0,
        "/contact": 0,
        "/cos_virtual": 0,
        "/mesaje": 0
    })

    for accesare in accesari:
        pagina = urlsplit(accesare["url"]).path
        numarari[pagina] += 1

    maxim = max(numarari.values())
    minim = min(numarari.values())

    pagini_maxim = [
        pagina for pagina, nr in numarari.items()
        if nr == maxim
    ]

    pagini_minim = [
        pagina for pagina, nr in numarari.items()
        if nr == minim
    ]

    # Afisarea initiala a statisticilor
    # html += "<h2>Statistici pagini</h2>"
    # html += (
    #     f"<p>Cele mai accesate pagini: "
    #     f"{', '.join(pagini_maxim)} ({maxim} accesari)</p>"
    # )
    # html += (
    #     f"<p>Cele mai putin accesate pagini: "
    #     f"{', '.join(pagini_minim)} ({minim} accesari)</p>"
    # )

    # return HttpResponse(html)

    # L2.T2.Ex7 - transmiterea datelor catre template
    context = {
        'lista': lista,
        'mesaj': mesaj,
        'afiseaza_numar': afiseaza_numar,
        'numar_accesari': len(accesari),
        'afiseaza_detalii': afiseaza_detalii,
        'accesari': accesari,
        'parametri': parametri,
        'tabel': tabel,
        'coloane': coloane,
        'randuri': randuri,
        'maxim': maxim,
        'minim': minim,
        'pagini_maxim': pagini_maxim,
        'pagini_minim': pagini_minim
    }
    messages.debug(request, f"Numar total de accesari: {len(accesari)}")
    return render(request, 'dulciuri/log.html', context)

#L2.1.5
def detalii_accesare(request, id):
    id = int(id)
    for accesare in accesari:
        if accesare["id"] == id:
            html = "<h1>Detalii accesare</h1>"
            html += f"<p>ID: {accesare['id']}</p>"
            html += f"<p>URL: {accesare['url']}</p>"
            html += f"<p>IP: {accesare['ip_client']}</p>"
            html += f"<p>Parametri: {accesare['parametri']}</p>"
            html += f"<p>Data: {accesare['data']}</p>"
            return HttpResponse(html)

    return HttpResponse(
        "Eroare: accesarea nu exista.",
        status=404
    )
def istoric(request):
    # return HttpResponse("<h1>Pagina Istoric</h1>")
    return render(request, 'dulciuri/istoric.html')


def despre(request):
    return render(request, 'dulciuri/despre.html')

def in_lucru(request):
    messages.warning(request, "Aceasta functionalitate nu este momentan disponibila.")
    return render(request, 'dulciuri/in_lucru.html')

# def trimite_email():
#     send_mail(
#         subject='Buna ziua!',
#         message='Aveti o programare. Reusiti sa ajungeti?',
#         html_message='<h1>Aveti o programare</h1><p>Reusiti sa ajungeti?</p>',
#         from_email='mariodjango2026@gmail.com',
#         recipient_list=['mariodjango2026@gmail.com'],
#         fail_silently=False,
#     )
    
# L6 -2.3
def genereaza_cod():
    return get_random_string(20)
#formularul de inregistrare pe care il completeza tilizator, daca avem date optionale se creeaza un profil
def inregistrare(request):
    if request.method == 'POST':
        formular = FormularInregistrare(request.POST)

        if formular.is_valid():
            with transaction.atomic():
                utilizator = formular.save(commit=False)
                utilizator.cod = genereaza_cod()
                utilizator.cod_generat_la = timezone.now()
                utilizator.save()

                tara = formular.cleaned_data['tara']
                judet = formular.cleaned_data['judet']
                oras = formular.cleaned_data['oras']
                strada = formular.cleaned_data['strada']

                if tara or judet or oras or strada:
                    Profil.objects.create(
                        utilizator=utilizator,
                        tara=tara,
                        judet=judet,
                        oras=oras,
                        strada=strada
                    )

            trimite_email_confirmare(request, utilizator)
            messages.success(request, "Verifica adresa de email!")
            return redirect('/')
        else:
            messages.error(request, "Inregistrarea a esuat. Verificati datele introduse.")
    else:
        formular = FormularInregistrare()
        messages.info(request, "Dupa inregistrare, trebuie sa confirmati adresa de email.")

    return render(request, 'dulciuri/inregistrare.html',
                {'formular': formular})
def autentificare(request):
    if request.method == 'POST':
        formular = FormularAutentificare(request, data=request.POST)

        if formular.is_valid():
            utilizator = formular.get_user()
            login(request, utilizator)

            if formular.cleaned_data['ramane_logat']:
                request.session.set_expiry(86400)
            else:
                request.session.set_expiry(0)

            salveaza_date_sesiune(request, utilizator)

            messages.success(request, "Autentificare reusita!")
            return redirect('profil')
        else:
            messages.error(request, "Autentificarea a esuat. Verificati datele introduse.")
    else:
        formular = FormularAutentificare()
        messages.info(request, "Bifati optiunea Ramane logat pentru a pastra sesiunea timp de 24 de ore.")

    return render(request, 'dulciuri/login.html',
                {'formular': formular})

def deconectare(request):
    if request.method == 'POST':
        logout(request)#functie django care face tot
        messages.success(request, "Te-ai deconectat cu succes!")

    return redirect('/')
#L6 2.5
def salveaza_date_sesiune(request, utilizator):
    profil = Profil.objects.filter(utilizator=utilizator).first()

    request.session['date_utilizator'] = {
        'username': utilizator.username,
        'nume': utilizator.last_name,
        'prenume': utilizator.first_name,
        'email': utilizator.email,
        'telefon': utilizator.telefon,
        'tara': profil.tara if profil else '',
        'judet': profil.judet if profil else '',
        'oras': profil.oras if profil else '',
        'strada': profil.strada if profil else ''
    }
    
@login_required(login_url='login') #decorator django
def profil(request):
    #verific daca dictionarul cu datele user este deja in sesiune
    if 'date_utilizator' not in request.session:
        salveaza_date_sesiune(request, request.user)

    date = request.session['date_utilizator']

    return render(request, 'dulciuri/profil.html',
                {'date': date})  
    
@login_required(login_url='login')
def schimba_parola(request):
    if request.method == 'POST':
        #formular standard django
        formular = PasswordChangeForm(request.user, request.POST)

        if formular.is_valid():
            utilizator = formular.save()
            update_session_auth_hash(request, utilizator)

            messages.success(request, "Parola a fost schimbata cu succes!")
            return redirect('profil')

    else:
        formular = PasswordChangeForm(request.user)

    return render(request, 'dulciuri/schimba_parola.html',
                {'formular': formular})
    
@login_required(login_url='login')
def editeaza_profil(request):
    utilizator = request.user
    profil = Profil.objects.filter(utilizator=utilizator).first()
    #folosesc instance=utilizator ca formularul sa inteleaga ca vreau
    #sa modific un utilizator existent nu sa creez unul nou
    if request.method == 'POST':
        formular = FormularEditareProfil(
            request.POST, instance=utilizator
        )

        if formular.is_valid():
            with transaction.atomic():
                formular.save()

                tara = formular.cleaned_data['tara']
                judet = formular.cleaned_data['judet']
                oras = formular.cleaned_data['oras']
                strada = formular.cleaned_data['strada']

                if profil or tara or judet or oras or strada:
                    Profil.objects.update_or_create(
                        utilizator=utilizator,
                        defaults={
                            'tara': tara,
                            'judet': judet,
                            'oras': oras,
                            'strada': strada
                        }
                    )

            salveaza_date_sesiune(request, utilizator)

            messages.success(request, "Datele au fost actualizate!")
            return redirect('profil')

    else:
        formular = FormularEditareProfil(
            instance=utilizator,
            initial={
                'tara': profil.tara if profil else '',
                'judet': profil.judet if profil else '',
                'oras': profil.oras if profil else '',
                'strada': profil.strada if profil else ''
            }
        )

    return render(request, 'dulciuri/editeaza_profil.html',
                {'formular': formular})    

# L7 - 1.3, 1.4
def trimite_email_confirmare(request, utilizator):
    link = request.build_absolute_uri(
        f'/confirma_mail/{utilizator.cod}/'
    )

    context = {
        'nume': utilizator.last_name,
        'prenume': utilizator.first_name,
        'username': utilizator.username,
        'link': link
    }

    html_content = render_to_string(
        'dulciuri/email_confirmare.html', context
    )

    msg = EmailMultiAlternatives(
        subject='Confirmare cont',
        body=f'Confirma adresa de email: {link}',
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[utilizator.email]
    )

    msg.attach_alternative(html_content, 'text/html')

    with open(settings.BASE_DIR / "dulciuri/static/dulciuri/imagini/logo.png", "rb") as f:
        logo = MIMEImage(f.read())
        logo.add_header("Content-ID", "<logo_site>")
        logo.add_header("Content-Disposition", "inline", filename="logo.png")
        msg.attach(logo)

    msg.send()

# L7 - 1.5
def confirma_mail(request, cod):
    utilizator = get_object_or_404(Utilizator, cod=cod)
    utilizator.email_confirmat = True
    utilizator.save()

    return HttpResponse("Adresa de email a fost confirmata!")

#LABORATOR 9 SITEMAPS
def produs(request, id):
    produs = get_object_or_404(Produs, id_produs=id)

    return render(request, 'dulciuri/produs.html',
                {'produs': produs})
    
    
def brand(request, id):
    obiect = get_object_or_404(Brand, id_brand=id)
    return render(request, 'dulciuri/detalii.html',
                {'obiect': obiect, 'titlu': obiect.nume})


def categorie(request, id):
    obiect = get_object_or_404(Categorie, id_categorie=id)
    return render(request, 'dulciuri/detalii.html',
                {'obiect': obiect, 'titlu': obiect.nume})


def oferta(request, id):
    obiect = get_object_or_404(Oferta, id_oferta=id)
    return render(request, 'dulciuri/detalii.html',
                {'obiect': obiect, 'titlu': obiect.tip})


def eveniment(request, id):
    obiect = get_object_or_404(Eveniment, id_eveniment=id)
    return render(request, 'dulciuri/detalii.html',
                {'obiect': obiect, 'titlu': obiect.nume})
    
    
# Laborator 8 - Task 1
def eroare_403(request, titlu='', mesaj_personalizat=''):
    nr_accesari = request.session.get('nr_403', 0) + 1
    request.session['nr_403'] = nr_accesari

    context = {
        'titlu': titlu,
        'mesaj_personalizat': mesaj_personalizat,
        'nr_accesari': nr_accesari,
        'N_MAX_403': settings.N_MAX_403
    }

    return render(request, 'dulciuri/403.html', context, status=403)

def interzis(request):
    return eroare_403(request, mesaj_personalizat="Nu aveti permisiunea necesara.")
