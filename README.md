# quasar-dashboard

Horizon panel for [Quasar](https://github.com/emanuelep57/quasar): the "Sensors" panel in the Project section.

From the panel a project can:

- see all the sensors, with its own status on each one
- register a sensor (paste the CSR generated on the device) and download its certificate, the CA certificate and the MQTT credentials
- request access to another project's sensor, allocate it (and get MQTT credentials) and release it
- on its own sensors: approve or remove access requests, delete the sensor

The panel has no logic of its own: every action calls the Quasar API with the token of the user logged in to Horizon. It appears only if a service of type `sensor` is in the Keystone catalog.

## Install with DevStack

Add both plugins to `local.conf`, Quasar first:

```
[[local|localrc]]
enable_plugin quasar https://github.com/emanuelep57/quasar
enable_plugin quasar-dashboard https://github.com/emanuelep57/quasar-dashboard
```

then run `stack.sh`.
