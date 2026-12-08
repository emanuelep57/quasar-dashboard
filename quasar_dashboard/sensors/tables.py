"""La tabella dei sensori: le colonne (e poi i pulsanti) del pannello."""

from horizon import tables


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
    # lo stato del progetto collegato: none, requested, approved o in_use
    status = tables.Column('status', verbose_name="Status")

    def get_object_id(self, device: dict) -> str:
        """L'id di una riga: l'id del dispositivo.

        device: un dispositivo, es. {"id": "3add...", "name": "esp32-aula3", ...}
        """
        # Horizon lo cercherebbe come device.id, ma i nostri dati sono dizionari
        return device['id']

    # impostazioni della tabella, lette da DataTable
    class Meta:
        # nome interno della tabella
        name = 'sensors'
        # titolo della tabella
        verbose_name = "Sensors"
