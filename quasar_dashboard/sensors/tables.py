"""La tabella dei sensori: le colonne e i pulsanti del pannello."""

from horizon import tables

from quasar_dashboard import api


# BatchAction: pulsante di Horizon che chiede conferma, chiama action(),
# mostra il messaggio e ricarica la tabella. "batch" perche' puo' agire
# su piu' righe insieme, noi la usiamo su una riga alla volta
class RequestAccess(tables.BatchAction):
    """Pulsante "Request access": chiede al proprietario di usare il dispositivo."""

    # nome interno del pulsante (sensors__request_access__<id>)
    name = 'request_access'

    # testo del pulsante e del messaggio dopo il clic.
    # count = quante righe sono state scelte (noi sempre una)
    @staticmethod
    def action_present(count: int) -> str:
        return "Request access"

    @staticmethod
    def action_past(count: int) -> str:
        return "Requested access"

    def allowed(self, request, device: dict = None) -> bool:
        """Il pulsante compare solo se il progetto non ha ancora chiesto."""
        return device is not None and device['status'] == 'none'

    def action(self, request, device_id: str):
        """Il clic: POST /v1/devices/<id>/access."""
        api.request_access(request, device_id)


class Release(tables.BatchAction):
    """Pulsante "Release": rilascia il dispositivo che il progetto sta usando."""

    name = 'release'

    @staticmethod
    def action_present(count: int) -> str:
        return "Release"

    @staticmethod
    def action_past(count: int) -> str:
        return "Released"

    def allowed(self, request, device: dict = None) -> bool:
        """Il pulsante compare solo se il progetto sta usando il dispositivo."""
        return device is not None and device['status'] == 'in_use'

    def action(self, request, device_id: str):
        """Il clic: DELETE /v1/devices/<id>/allocation."""
        api.release(request, device_id)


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
        # Horizon lo cercherebbe come device.id, ma i nostri dati sono dizionari
        return device['id']

    def get_object_display(self, device: dict) -> str:
        """Il nome della riga nei messaggi, es. "Requested access: esp32-prova"."""
        # come per l'id: Horizon cercherebbe device.name
        return device['name']

    # impostazioni della tabella, lette da DataTable
    class Meta:
        # nome interno della tabella
        name = 'sensors'
        # titolo della tabella
        verbose_name = "Sensors"
        # i pulsanti di ogni riga: Horizon mostra solo quelli con allowed() vero
        row_actions = (RequestAccess, Release)
