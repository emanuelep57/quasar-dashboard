"""Il form per registrare un sensore."""

import requests

# forms: i form di Horizon (campi, controlli, messaggi di errore)
from horizon import forms

from quasar_dashboard import api


# SelfHandlingForm: form di Horizon che controlla i campi e poi chiama handle()
class RegisterSensor(forms.SelfHandlingForm):
    """Registrazione di un dispositivo: i campi di POST /v1/devices.
    """

    # un campo per ogni chiave del corpo JSON, label = testo sopra il campo
    name = forms.CharField(label="Name")
    type = forms.CharField(label="Type", help_text="e.g. DHT11")
    location = forms.CharField(label="Location", help_text="e.g. aula3")
    # capacity = quanti progetti possono usarlo insieme
    capacity = forms.IntegerField(label="Capacity", min_value=1, initial=1)
    # Textarea = riquadro su piu' righe, per incollare il file .csr
    csr = forms.CharField(label="CSR", widget=forms.Textarea())

    def handle(self, request, data: dict) -> bool:
        """Il clic su Register: POST /v1/devices.

        data: i campi gia' controllati, es. {"name": "esp32-aula3", ...}
        restituisce True se Quasar ha registrato, False per restare sul form
        """
        try:
            credentials = api.register_device(request, data)
        except requests.RequestException as e:
            # il motivo di Quasar, es. {"error": "device esp32-aula3 already exists"}
            reason = e.response.text if e.response is not None else str(e)
            # errore mostrato in cima al form
            self.api_error("Unable to register sensor: %s" % reason)
            return False
        # come per Allocate: la leggono la pagina credenziali e i pulsanti Download
        request.session['quasar_credentials'] = credentials
        return True
