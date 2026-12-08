"""Le pagine del pannello "Sensors"."""

from horizon import tables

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
        return []
