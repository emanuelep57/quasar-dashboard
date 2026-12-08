"""Gli indirizzi del pannello: per ogni indirizzo, quale vista costruisce la pagina.

Horizon toglie la parte che conosce gia' (/dashboard/project/sensors/) e
confronta quello che resta con le regole di urlpatterns.
"""

from django.urls import re_path

from quasar_dashboard.sensors import views

# elenco di regole "indirizzo -> vista": Horizon cerca proprio questo nome
urlpatterns = [
    # ^$ = testo vuoto
    # quindi e' la pagina principale del pannello, la tabella.
    re_path(r'^$', views.IndexView.as_view(), name='index'),
]
