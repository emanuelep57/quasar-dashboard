"""Gli indirizzi del pannello: per ogni indirizzo, quale vista costruisce la pagina.

Horizon toglie la parte che conosce gia' (/dashboard/project/sensors/) e
confronta quello che resta con le regole di urlpatterns.
"""

from django.urls import re_path

from quasar_dashboard.sensors import views

# elenco di regole "indirizzo -> vista"
urlpatterns = [
    # ^$ = testo vuoto
    # quindi e' la pagina principale del pannello, la tabella.
    re_path(r'^$', views.IndexView.as_view(), name='index'),
    # il form per registrare un sensore
    re_path(r'^register/$', views.RegisterView.as_view(), name='register'),
    # la pagina con utente e password MQTT, dopo Allocate
    re_path(r'^credentials/$', views.CredentialsView.as_view(),
            name='credentials'),
    # i file delle credenziali: certificate, ca, mqtt o tailscale (auth key)
    re_path(r'^credentials/(?P<kind>certificate|ca|mqtt|tailscale)/$', views.download,
            name='download'),
    # la pagina delle richieste di un dispositivo
    re_path(r'^(?P<device_id>[^/]+)/$', views.DetailView.as_view(),
            name='detail'),
]
