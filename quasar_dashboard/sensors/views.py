"""Le pagine del pannello "Sensors"."""

from django import shortcuts
import requests
from horizon import messages
from horizon import tables
# views: le pagine di Horizon con menu e intestazione
from horizon import views

from quasar_dashboard import api
# importato come sensors_tables perche' tables e' gia' il modulo di Horizon
from quasar_dashboard.sensors import tables as sensors_tables


class IndexView(tables.DataTableView):
    """La pagina principale del pannello: la tabella dei sensori.

    eredita da DataTableView di Horizon, che sa gia' costruire una pagina con
    una tabella e ha il suo template HTML: qui si dice solo quale tabella e
    quali dati
    """

    # quale tabella: le colonne stanno in tables.py
    table_class = sensors_tables.SensorsTable
    # titolo in cima alla pagina e nella scheda del browser
    page_title = "Sensors"

    def get_data(self):
        """Le righe della tabella, una per ogni elemento della lista.

        DataTableView la chiama quando costruisce la pagina.
        """
        try:
            # GET /v1/devices con il token dell'utente collegato
            devices = api.list_devices(self.request)
        except requests.RequestException:
            # Quasar non risponde o risponde con un errore: avviso rosso in
            # cima alla pagina e tabella vuota
            messages.error(self.request, "Unable to retrieve sensors.")
            return []

        # sui dispositivi del progetto collegato lo stato diventa owner:
        # il proprietario non chiede l'accesso ai suoi
        for device in devices:
            if device['project_id'] == self.request.user.project_id:
                device['status'] = 'owner'
        return devices


class CredentialsView(views.HorizonTemplateView):
    """
    La pagina con utente e password MQTT, mostrata una volta sola.

    i dati li salva nella sessione il pulsante Allocate
    """

    # il file HTML della pagina, in templates/sensors/
    template_name = 'project/sensors/credentials.html'
    # titolo in cima alla pagina e nella scheda del browser
    page_title = "MQTT credentials"

    def get(self, request, *args, **kwargs):
        """Django la chiama quando il browser apre la pagina."""
        # pop legge e cancella: ricaricando la pagina non ci sono piu'
        credentials = request.session.pop('quasar_credentials', None)
        if credentials is None:
            # niente da mostrare (Allocate fallito o pagina ricaricata):
            # si torna alla tabella
            return shortcuts.redirect('horizon:project:sensors:index')
        # render_to_response: passa i valori al template HTML
        # get_context_data: i valori che il template puo' usare 
        return self.render_to_response(
            self.get_context_data(credentials=credentials, **kwargs))
