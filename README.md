# quasar-dashboard

Pannello di Horizon per [Quasar](https://github.com/emanuelep57/quasar): aggiunge la voce **Sensors** nella sezione Project.

Dal pannello un progetto può:

- vedere tutte le schede registrate, con i loro sensori e il proprio stato su ognuna;
- registrare una scheda (nome, sensori, posizione, capacità e la CSR generata per la scheda) e scaricare il certificato firmato, il certificato della CA, le credenziali MQTT e la auth key Tailscale;
- chiedere l'accesso alla scheda di un altro progetto, allocarla per ricevere le credenziali MQTT e rilasciarla;
- sulle proprie schede: approvare o rifiutare le richieste di accesso e cancellare la scheda.

Ogni azione del pannello corrisponde a una chiamata all'API di Quasar, fatta con il token dell'utente collegato a Horizon: è Quasar a controllare i permessi e a fare il lavoro. Il pannello compare solo se nel catalogo di Keystone c'è un servizio di tipo `sensor`.

## Installazione con DevStack

Nel `local.conf` vanno abilitati entrambi i plugin, prima Quasar:

```
[[local|localrc]]
enable_plugin quasar https://github.com/emanuelep57/quasar
enable_plugin quasar-dashboard https://github.com/emanuelep57/quasar-dashboard
```

poi si lancia `stack.sh`.
