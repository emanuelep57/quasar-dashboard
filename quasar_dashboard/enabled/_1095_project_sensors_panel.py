"""Registra il pannello "Sensors" in Horizon.

Horizon non cerca i pannelli da solo: all'avvio legge i file delle cartelle
enabled, uno per pannello, e li aggiunge al menu. quelli di Horizon stanno in
openstack_dashboard/enabled, quelli dei plugin in openstack_dashboard/local/enabled:
il plugin DevStack copia questo file li'. il file contiene solo variabili:
se lo togli il pannello sparisce dal menu, anche se il codice resta installato.

Horizon legge i file in ordine di nome: _1095 = subito dopo API Access (_1090).
"""

# nome breve del pannello identificativo in Horizon.
PANEL = 'sensors'
# la sezione del menu: Progetto.
PANEL_DASHBOARD = 'project'
# il gruppo dentro la sezione, in questo caso quello di default
PANEL_GROUP = 'default'

# dove sta la classe che descrive il pannello
ADD_PANEL = 'quasar_dashboard.sensors.panel.Sensors'
