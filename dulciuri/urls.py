from django.urls import path, re_path
from . import views
from django.contrib.sitemaps import GenericSitemap
from django.contrib.sitemaps.views import sitemap
from .sitemaps import VederiStaticeSitemap
from .models import Produs, Brand, Categorie, Oferta, Eveniment

info_produse = {
    'queryset': Produs.objects.all(),
}

info_produse = {
    'queryset': Produs.objects.all().order_by('id_produs'),
}

sitemaps = {
    'produse': GenericSitemap(
        info_produse, priority=0.8, changefreq='weekly'
    ),
    'branduri': GenericSitemap(
        {'queryset': Brand.objects.all()},
        priority=0.6, changefreq='monthly'
    ),
    'categorii': GenericSitemap(
        {'queryset': Categorie.objects.all()},
        priority=0.7, changefreq='monthly'
    ),
    'oferte': GenericSitemap(
        {'queryset': Oferta.objects.all().order_by('id_oferta')},
        priority=0.8, changefreq='daily'
    ),
    'evenimente': GenericSitemap(
        {'queryset': Eveniment.objects.all().order_by('id_eveniment')},
        priority=0.7, changefreq='weekly'
    ),
    'static': VederiStaticeSitemap,
}

urlpatterns = [
    path('', views.index, name='index'),
    path('info', views.info, name='info'),
    path('produse', views.afis_produse, name='produse'),
    path('mesaje', views.afisare, name='mesaje'),
    path('log', views.log, name='log'),
    path('istoric', views.istoric, name='istoric'),
    path('despre', views.despre, name='despre'),
    path('contact', views.in_lucru, name='contact'),
    path('cos_virtual', views.in_lucru, name='cos_virtual'),
    path('inregistrare/', views.inregistrare, name='inregistrare'),
    path('confirma_mail/<str:cod>/', views.confirma_mail, name='confirma_mail'),
    re_path( r'^accesare(?P<id>\d+)/?$',views.detalii_accesare,name='detalii_accesare'),
    path('login/', views.autentificare, name='login'),
    path('logout/', views.deconectare, name='logout'),
    path('profil/', views.profil, name='profil'),
    path('schimba_parola/', views.schimba_parola, name='schimba_parola'),
    path('editeaza_profil/', views.editeaza_profil, name='editeaza_profil'),
    path('produs/<int:id>/', views.produs, name='produs'),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='sitemap'),
    path('brand/<int:id>/', views.brand, name='brand'),
    path('categorie/<int:id>/', views.categorie, name='categorie'),
    path('oferta/<int:id>/', views.oferta, name='oferta'),
    path('eveniment/<int:id>/', views.eveniment, name='eveniment'),
    path('interzis', views.interzis, name='interzis'),
]
