from django.contrib import admin
from .models import Produs, Brand, Categorie, Stoc_Produs, Eveniment, Oferta, Utilizator, Profil, Comanda, Produs_Comanda,Angajat, Departament, Recenzie, Voucher, Favorite
from django.utils.html import format_html
from decimal import Decimal
from django.contrib.auth.admin import UserAdmin

# lab4,T1.1 schimba ordinea la ce afisez, afisez categorie si brand relatie M:1
class ProdusAdmin(admin.ModelAdmin):
    list_display = ('nume', 'categorie', 'brand', 'pret_colorat', 'id_produs')
    search_fields =('nume', 'brand__nume')
    search_help_text= 'Cauta produse dupa nume sau brand'
    list_filter=('brand','categorie')#ex.5
    list_per_page=5#ex.6
    fieldsets = (
    ('Informatii principale', {
        'fields': ('nume', 'pret', 'brand', 'categorie', 'aroma', 'continut')
    }), #ex.7 informatiile optionale(atributele) care au in models.py blank=true
    ('Informatii suplimentare', {
        'fields': ('descriere', 'imagine'), # se gaseste la adaugarea unui produs nou
        'classes': ('collapse',), 
    }),
)
    @admin.display(description='Pret')
    def pret_colorat(self,obj):
        return format_html('<strong style="color:green;">{} lei</strong>',obj.pret)
    #l4 t1 ex.10 2 actiuni
    actions = ('scumpeste', 'ieftineste')
    #scumpire cu 10%
    @admin.action(description='Scumpeste produsele cu 10%%')
    def scumpeste(self, request, queryset):
        for produs in queryset:
            produs.pret = round(produs.pret * Decimal('1.10'), 2)
            produs.save()
    #ieftinire cu 10%        
    @admin.action(description='Ieftineste produsele cu 10%%')
    def ieftineste(self, request, queryset):
        for produs in queryset:
            produs.pret = round(produs.pret * Decimal('0.90'), 2)
            produs.save()

class BrandAdmin(admin.ModelAdmin):
    list_display=('nume', 'descriere', 'website_bold' )
    search_fields=('nume', 'descriere')
    search_help_text ='Cauta brand-ul dupa nume sau descriere'
    @admin.display(description='Website')
    def website_bold(self,obj):
        return format_html('<strong>{}</strong>', obj.website or '-')
class CategorieAdmin(admin.ModelAdmin):
    list_display=('nume', 'descriere', 'activa' )
    search_fields=('nume','activa')
    search_help_text='Cauta categoria dorita dupa nume sau daca este activa'

class Stoc_ProdusAdmin(admin.ModelAdmin):
    list_display=('cantitate', 'cost', 'data_intrare', 'produs' )
    ordering=('cantitate','-cost','-data_intrare')#ex.4
    search_fields=('cantitate','cost')
    search_help_text='Cauta stocul de produs dupa cantitate sau dupa costul de achiziitie'

class EvenimentAdmin(admin.ModelAdmin):
    list_display=('nume', 'descriere', 'data_incepere', 'data_final')
    search_fields=('nume', 'data_incepere')
    search_help_text='Cauta evenimentul dupa nume sau data_incepere'

class OfertaAdmin(admin.ModelAdmin):
    list_display=('tip', 'descriere','discount_rosu','data_inceput', 'data_final' )
    search_fields=('tip', 'discount')
    search_help_text='Cauta oferta dupa tip sau discount'
    @admin.display(description='Discount')
    def discount_rosu(self,obj):
        return format_html('<strong style="color:red;">{}%</strong>',obj.discount)
    

#ex.8 despre titlu header,redirectionare pagina principala

admin.site.site_header ='Pagina de Administrare Magazin de Dulciuri'
admin.site.site_title ='Admin Magazin Dulciuri'
admin.site.index_title='Panou de admistrare'
admin.site.site_url='/'





admin.site.register(Produs, ProdusAdmin)
admin.site.register(Brand,BrandAdmin)
admin.site.register(Categorie,CategorieAdmin)
admin.site.register(Stoc_Produs,Stoc_ProdusAdmin)
admin.site.register(Eveniment,EvenimentAdmin)
admin.site.register(Oferta,OfertaAdmin)
admin.site.register(Utilizator, UserAdmin)
admin.site.register(Profil)
admin.site.register(Comanda)
admin.site.register(Produs_Comanda)
admin.site.register(Angajat)
admin.site.register(Departament)
admin.site.register(Recenzie)
admin.site.register(Voucher)
admin.site.register(Favorite)
#slide 17 curs 8
