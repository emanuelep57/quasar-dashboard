"""La tabella dei sensori: le colonne e i pulsanti del pannello."""

# reverse_lazy: dal nome di una regola di urls.py ricava l'indirizzo
from django.urls import reverse_lazy

from horizon import tables
from quasar_dashboard import api


# BatchAction: pulsante di Horizon che chiede conferma, chiama action(),
# mostra il messaggio e ricarica la tabella.
class RequestAccess(tables.BatchAction):
    """Pulsante "Request access": chiede al proprietario di usare il dispositivo."""

    # nome interno del pulsante
    name = 'request_access'

    # testo del pulsante e del messaggio dopo il clic.
    @staticmethod
    def action_present(count: int) -> str:
        return "Request access"

    @staticmethod
    def action_past(count: int) -> str:
        return "Requested access"

    def allowed(self, request, device: dict) -> bool:
        """Il pulsante compare solo se il progetto non ha ancora chiesto."""
        return device['status'] == 'none'

    def action(self, request, device_id: str):
        """Il clic: POST /v1/devices/<id>/access."""
        api.request_access(request, device_id)


class Allocate(tables.BatchAction):
    """Pulsante "Allocate": il progetto inizia a usare il dispositivo."""

    # nome interno del pulsante
    name = 'allocate'
    # dopo il clic si va alla pagina credenziali invece di ricaricare la tabella.
    success_url = reverse_lazy('horizon:project:sensors:credentials')

    @staticmethod
    def action_present(count: int) -> str:
        return "Allocate"

    @staticmethod
    def action_past(count: int) -> str:
        return "Allocated"

    def allowed(self, request, device: dict) -> bool:
        """Il pulsante compare solo se il proprietario ha approvato."""
        return device['status'] == 'approved'

    def action(self, request, device_id: str):
        """Il clic: POST /v1/devices/<id>/allocation."""
        # la risposta 201 di Quasar: utente e password MQTT
        credentials = api.allocate(request, device_id)
        # la risposta non ha il nome del dispositivo, che serve alla pagina per
        # il topic quasar/<nome>/#: lo si prende dalla riga della tabella.
        credentials['name'] = self.table.get_object_by_id(device_id)['name']
        # salvata nella sessione (sul server): la pagina credenziali la legge
        # una volta sola e poi la cancella
        request.session['quasar_credentials'] = credentials


class Release(tables.BatchAction):
    """Pulsante "Release": rilascia il dispositivo che il progetto sta usando."""

    # nome interno del pulsante (sensors__release__<id>)
    name = 'release'

    @staticmethod
    def action_present(count: int) -> str:
        return "Release"

    @staticmethod
    def action_past(count: int) -> str:
        return "Released"

    def allowed(self, request, device: dict) -> bool:
        """Il pulsante compare solo se il progetto sta usando il dispositivo."""
        return device['status'] == 'in_use'

    def action(self, request, device_id: str):
        """Il clic: DELETE /v1/devices/<id>/allocation."""
        api.release(request, device_id)


# LinkAction: pulsante che apre un'altra pagina (qui il form)
class RegisterSensor(tables.LinkAction):
    """Pulsante "Register sensor", sopra la tabella."""

    name = 'register'
    verbose_name = "Register sensor"
    # la regola register di urls.py
    url = 'horizon:project:sensors:register'
    # ajax-modal: apre il form in una finestra sopra la tabella
    classes = ("ajax-modal",)
    icon = "plus"


class SensorsTable(tables.DataTable):
    """Una riga per ogni dispositivo restituito da GET /v1/devices.

    eredita da DataTable di Horizon, che sa gia' disegnare la tabella:
    qui si dicono solo le colonne. le righe le da' get_data() di views.py
    """

    # una colonna per ogni campo del dispositivo da mostrare.
    # il primo argomento e' il nome del campo nel dizionario,
    # verbose_name e' l'intestazione scritta sopra la colonna
    name = tables.Column('name', verbose_name="Name")
    # il progetto proprietario del dispositivo
    project_id = tables.Column('project_id', verbose_name="Owner")
    # lo stato del progetto collegato: owner, none, requested, approved o in_use
    status = tables.Column('status', verbose_name="Status")

    def get_object_id(self, device: dict) -> str:
        """L'id di una riga: l'id del dispositivo.

        device: un dispositivo, es. {"id": "3add...", "name": "esp32-aula3", ...}
        """
        return device['id']

    def get_object_display(self, device: dict) -> str:
        """Il nome della riga nei messaggi, es. "Requested access: esp32-prova"."""
        # la chiama Horizon (non noi) quando scrive i messaggi dei pulsanti
        return device['name']

    # impostazioni della tabella, lette da DataTable
    class Meta:
        # nome interno della tabella
        name = 'sensors'
        # titolo della tabella
        verbose_name = "Sensors"
        # i pulsanti sopra la tabella
        table_actions = (RegisterSensor,)
        # i pulsanti di ogni riga: Horizon mostra solo quelli con allowed() vero
        row_actions = (RequestAccess, Allocate, Release)
