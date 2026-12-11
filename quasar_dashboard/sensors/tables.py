"""La tabella dei sensori: le colonne e i pulsanti del pannello."""

from django.urls import reverse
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
        # salvata nella sessione: la leggono la pagina credenziali e i
        # pulsanti Download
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


# DeleteAction: una BatchAction rossa, per cancellare: al clic chiama delete()
class DeleteSensor(tables.DeleteAction):
    """Pulsante "Delete": il proprietario cancella il suo dispositivo."""

    @staticmethod
    def action_present(count: int) -> str:
        return "Delete"

    @staticmethod
    def action_past(count: int) -> str:
        return "Deleted"

    def allowed(self, request, device: dict) -> bool:
        """Il pulsante compare solo sui dispositivi del progetto collegato."""
        return device['status'] == 'owner'

    def delete(self, request, device_id: str):
        """Il clic: DELETE /v1/devices/<id>, il certificato va nella CRL."""
        api.delete_device(request, device_id)


def detail_link(device: dict) -> str:
    """
    L'indirizzo della pagina delle richieste, solo per i propri dispositivi.

    None = nessun link (le richieste le vede solo il proprietario)
    """
    if device['status'] != 'owner':
        return None
    # reverse: dal nome della regola e dall'id ricava l'indirizzo
    return reverse('horizon:project:sensors:detail', args=[device['id']])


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
    # sui propri dispositivi il nome porta alla pagina delle richieste di accesso
    name = tables.Column('name', verbose_name="Name", link=detail_link)
    # i sensori della scheda, letti da Quasar (trait di Placement): ["dht11", "pir"] -> "dht11, pir"
    types = tables.Column(lambda device: ", ".join(device['types']),
                          verbose_name="Sensors")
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
        row_actions = (RequestAccess, Allocate, Release, DeleteSensor)


class Approve(tables.BatchAction):
    """Pulsante "Approve": il proprietario approva la richiesta di un progetto."""

    name = 'approve'

    @staticmethod
    def action_present(count: int) -> str:
        return "Approve"

    @staticmethod
    def action_past(count: int) -> str:
        return "Approved"

    def allowed(self, request, access: dict) -> bool:
        """Il pulsante compare solo sulle richieste non ancora approvate."""
        return not access['approved']

    def action(self, request, project_id: str):
        """Il clic: PUT /v1/devices/<id>/access/<progetto>."""
        # kwargs = i pezzi dell'indirizzo della pagina: qui l'id del dispositivo
        api.approve(request, self.table.kwargs['device_id'], project_id)


class RemoveAccess(tables.DeleteAction):
    """Pulsante "Remove": rifiuta la richiesta o toglie l'accesso al progetto."""

    name = 'remove'

    @staticmethod
    def action_present(count: int) -> str:
        return "Remove"

    @staticmethod
    def action_past(count: int) -> str:
        return "Removed"

    def delete(self, request, project_id: str):
        """Il clic: DELETE /v1/devices/<id>/access/<progetto>.

        se il progetto stava usando il dispositivo, Quasar libera anche il posto
        """
        api.remove_access(request, self.table.kwargs['device_id'], project_id)


class AccessTable(tables.DataTable):
    """Le richieste di accesso a un dispositivo: una riga per progetto."""

    project_id = tables.Column('project_id', verbose_name="Project")
    approved = tables.Column('approved', verbose_name="Approved")

    def get_object_id(self, access: dict) -> str:
        """L'id di una riga: l'id del progetto che ha chiesto."""
        return access['project_id']

    def get_object_display(self, access: dict) -> str:
        """Il nome della riga nei messaggi, es. "Approved: 7e10..."."""
        return access['project_id']

    class Meta:
        name = 'access'
        verbose_name = "Access requests"
        row_actions = (Approve, RemoveAccess)
