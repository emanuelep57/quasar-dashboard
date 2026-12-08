"""Le chiamate del pannello a quasar-api."""


import requests
# funzioni di Horizon comuni a tutti i servizi
from openstack_dashboard.api import base


def list_devices(request) -> list:
    """
    Tutti i dispositivi, con lo stato del progetto collegato a Horizon.

    request: la richiesta di Django, con l'utente collegato e il suo token
    """
    # url_for cerca nel catalogo Keystone il servizio di tipo sensor e da'
    # il suo indirizzo (es. http://192.168.122.38/quasar), poi si attacca la chiamata
    url = base.url_for(request, 'sensor') + '/v1/devices'
    # il token dell'utente collegato: Quasar vede il suo progetto e i suoi ruoli
    headers = {'X-Auth-Token': request.user.token.id}

    resp = requests.get(url, headers=headers)
    # se Quasar risponde con un errore (es. 401, 403) la funzione si ferma qui
    resp.raise_for_status()
    # viene restituita una lista di dizionari, uno per ogni dispositivo
    return resp.json()['devices']
