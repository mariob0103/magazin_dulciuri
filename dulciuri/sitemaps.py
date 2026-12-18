from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class VederiStaticeSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.5

    def items(self):
        return ['index', 'produse', 'istoric', 'despre',
                'contact', 'inregistrare', 'login']

    def location(self, item):
        return reverse(item)