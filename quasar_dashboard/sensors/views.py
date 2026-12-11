"""Le pagine del pannello "Sensors"."""

from django import http
from django import shortcuts
from django.urls import reverse_lazy
# Content-Disposition: attachment = il browser salva il file invece di mostrarlo
from django.utils.http import content_disposition_header
import requests
from horizon import forms
from horizon import messages
from horizon import tables
# views: le pagine di Horizon con menu e intestazione
from horizon import views

from quasar_dashboard import api
from quasar_dashboard.sensors import forms as sensors_forms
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
    La pagina con utente e password MQTT e, dopo Register, i certificati.

    i dati li salvano nella sessione Allocate e Register: restano li' finche'
    un'altra registrazione o allocazione non li sostituisce o l'utente esce,
    cosi' i pulsanti Download possono leggerli (come le Application Credentials)
    """

    # il file HTML della pagina, in templates/sensors/
    template_name = 'project/sensors/credentials.html'
    # titolo in cima alla pagina e nella scheda del browser
    page_title = "MQTT credentials"

    def get(self, request, *args, **kwargs):
        """Django la chiama quando il browser apre la pagina."""
        credentials = request.session.get('quasar_credentials')
        if credentials is None:
            # niente da mostrare (Allocate fallito o sessione nuova):
            # si torna alla tabella
            return shortcuts.redirect('horizon:project:sensors:index')
        # render_to_response: passa i valori al template HTML
        # get_context_data: i valori che il template puo' usare 
        return self.render_to_response(
            self.get_context_data(credentials=credentials, **kwargs))


def download(request, kind: str):
    """Un file delle credenziali appena mostrate, da salvare sul computer.

    come download_rc_file delle Application Credentials di Horizon: i dati
    vengono dalla sessione, la risposta e' un allegato di testo.
    kind: certificate (certificato del dispositivo), ca (certificato della CA)
    o mqtt (utente e password per leggere i dati),
    tailscale (auth key con cui la scheda entra nella tailnet)
    """
    credentials = request.session.get('quasar_credentials')
    if credentials is None:
        raise http.Http404
    name = credentials['name']
    if kind == 'mqtt':
        filename = name + '-mqtt.txt'
        content = ("username: %s\npassword: %s\nport: 8884 (TLS)\n"
                   "topic: quasar/%s/#\n" % (credentials['mqtt_username'],
                                             credentials['mqtt_password'], name))
    # il certificato del dispositivo c'e' solo dopo Register, la CA anche dopo Allocate
    elif kind == 'certificate' and 'certificate' in credentials:
        filename, content = name + '.crt', credentials['certificate']
    elif kind == 'ca' and 'ca_certificate' in credentials:
        filename, content = 'ca.crt', credentials['ca_certificate']
    elif kind == 'tailscale' and 'tailscale_auth_key' in credentials:
        filename, content = 'tailscale.key', credentials['tailscale_auth_key']
    else:
        raise http.Http404
    response = http.HttpResponse(content, content_type='text/plain')
    response['Content-Disposition'] = content_disposition_header(True, filename)
    return response


class RegisterView(forms.ModalFormView):
    """La finestra con il form di registrazione.

    eredita da ModalFormView di Horizon, che mostra il form, chiama handle()
    e, se va bene, porta a success_url
    """

    form_class = sensors_forms.RegisterSensor
    # il form si apre solo nella finestra sopra la tabella: un solo template.
    # ajax_template_name = quello per la finestra (altrimenti Horizon
    # cercherebbe _register.html)
    template_name = ajax_template_name = 'project/sensors/register.html'
    # dove il form manda i campi: questa stessa pagina
    submit_url = reverse_lazy('horizon:project:sensors:register')
    # dopo la registrazione: la pagina con certificati e credenziali
    success_url = reverse_lazy('horizon:project:sensors:credentials')
    # testo del pulsante del form e titolo della finestra
    submit_label = page_title = "Register sensor"


class DetailView(tables.DataTableView):
    """La pagina delle richieste di accesso a un proprio dispositivo."""

    table_class = sensors_tables.AccessTable
    page_title = "Access requests"

    def get_data(self):
        """Le righe: GET /v1/devices/<id>/access."""
        # kwargs = gli argomenti della URL, es. device_id
        try:
            return api.list_access(self.request, self.kwargs['device_id'])
        except requests.RequestException:
            messages.error(self.request, "Unable to retrieve access requests.")
            return []
