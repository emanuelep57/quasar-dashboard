"""Le chiamate del pannello a quasar-api."""


import requests
# funzioni di Horizon comuni a tutti i servizi
from openstack_dashboard.api import base


def _call(request, method: str, path: str, body: dict = None) -> requests.Response:
    """Chiama quasar-api con il token dell'utente collegato a Horizon.

    request: la richiesta di Django, con l'utente collegato e il suo token
    method: il metodo HTTP, es. 'GET', 'POST', 'DELETE'
    path: la chiamata, es. '/v1/devices'
    body: il corpo JSON della richiesta, solo per la registrazione
    """
    # url_for cerca nel catalogo Keystone il servizio di tipo sensor e da'
    # il suo indirizzo (es. http://192.168.122.38/quasar), poi si attacca la chiamata
    url = base.url_for(request, 'sensor') + path
    # il token dell'utente collegato: Quasar vede il suo progetto e i suoi ruoli
    headers = {'X-Auth-Token': request.user.token.id}

    resp = requests.request(method, url, headers=headers, json=body)
    # se Quasar risponde con un errore (es. 401, 403) la funzione si ferma qui
    resp.raise_for_status()
    return resp


def register_device(request, device: dict) -> dict:
    """Il progetto collegato registra un dispositivo e ne diventa proprietario.

    device: i campi del form, es. {"name": "esp32-aula3", "types": ["DHT11", "PIR"],
    "location": "aula3", "capacity": 2, "csr": "-----BEGIN CERTIFICATE REQUEST..."}
    restituisce la risposta 201 di Quasar: certificati e utente e password MQTT
    """
    return _call(request, 'POST', '/v1/devices', device).json()


def list_devices(request) -> list:
    """Tutti i dispositivi, con lo stato del progetto collegato a Horizon."""
    # viene restituita una lista di dizionari, uno per ogni dispositivo
    return _call(request, 'GET', '/v1/devices').json()['devices']


def request_access(request, device_id: str):
    """Il progetto collegato chiede al proprietario di usare il dispositivo.

    device_id: l'id del dispositivo, es. "facba846-..."
    """
    _call(request, 'POST', '/v1/devices/%s/access' % device_id)


def allocate(request, device_id: str) -> dict:
    """Il progetto collegato inizia a usare il dispositivo (occupa un posto).

    device_id: l'id del dispositivo
    restituisce la risposta 201 di Quasar, es. {"device_id": ...,
    "project_id": ..., "mqtt_username": ..., "mqtt_password": ...}
    """
    return _call(request, 'POST',
                 '/v1/devices/%s/allocation' % device_id).json()


def release(request, device_id: str):
    """Il progetto collegato rilascia il dispositivo che sta usando.

    device_id: l'id del dispositivo, es. "3add71a3-..."
    """
    _call(request, 'DELETE', '/v1/devices/%s/allocation' % device_id)


def delete_device(request, device_id: str):
    """Il proprietario cancella il suo dispositivo (e ne revoca il certificato).

    device_id: l'id del dispositivo, es. "3add71a3-..."
    """
    _call(request, 'DELETE', '/v1/devices/%s' % device_id)


def list_access(request, device_id: str) -> list:
    """Le richieste di accesso a un dispositivo, visibili solo al proprietario.

    restituisce es. [{"project_id": "7e10...", "approved": false}, ...]
    """
    return _call(request, 'GET',
                 '/v1/devices/%s/access' % device_id).json()['access']


def approve(request, device_id: str, project_id: str):
    """Il proprietario approva la richiesta di un progetto."""
    _call(request, 'PUT', '/v1/devices/%s/access/%s' % (device_id, project_id))


def remove_access(request, device_id: str, project_id: str):
    """Il proprietario rifiuta la richiesta o toglie l'accesso a un progetto."""
    _call(request, 'DELETE',
          '/v1/devices/%s/access/%s' % (device_id, project_id))
