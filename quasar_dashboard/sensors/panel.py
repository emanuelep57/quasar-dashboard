"""Il pannello "Sensors": titolo, indirizzo e quando mostrarlo."""

import horizon


class Sensors(horizon.Panel):
    """
    Il pannello dei sensori di Quasar, nella sezione Project.
    Eredita da horizon.Panel, che fornisce le funzioni di base per un pannello di Horizon.
    """

    # titolo nel menu e in cima alla pagina
    name = "Sensors"
    # nome breve che diventa l'indirizzo:
    # /dashboard/project/sensors/
    slug = 'sensors'
    # il pannello compare solo se c'e'
    # un servizio di tipo sensor, cioe' Quasar
    permissions = ('openstack.services.sensor',)
