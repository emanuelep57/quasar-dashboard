#!/bin/bash
# quasar-dashboard - plugin DevStack: aggiunge a Horizon il pannello "Sensors"

# install: installa il pannello nel venv dove gira Horizon
function install_quasar_dashboard {
    # da qui Horizon puo' importare quasar_dashboard
    setup_develop $QUASAR_DASHBOARD_DIR
}

# post-config: registra il pannello in Horizon
function configure_quasar_dashboard {
    # copia il file enabled in local/enabled, la cartella dei pannelli dei
    # plugin che Horizon legge all'avvio. HORIZON_DIR lo definisce DevStack
    cp $QUASAR_DASHBOARD_DIR/quasar_dashboard/enabled/$QUASAR_DASHBOARD_ENABLED \
        $HORIZON_DIR/openstack_dashboard/local/enabled/
}

# clean: toglie il pannello da Horizon
function cleanup_quasar_dashboard {
    # senza il file enabled il pannello sparisce dal menu
    rm -f $HORIZON_DIR/openstack_dashboard/local/enabled/$QUASAR_DASHBOARD_ENABLED
}

# stack.sh chiama questo file una volta per fase:
# $1 = cosa sta facendo (stack, clean), $2 = la fase di stack.sh.
# tutto solo se Horizon e' acceso nel local.conf
if is_service_enabled horizon; then

    if [[ "$1" == "stack" && "$2" == "install" ]]; then
        echo_summary "quasar-dashboard: install"
        install_quasar_dashboard

    elif [[ "$1" == "stack" && "$2" == "post-config" ]]; then
        echo_summary "quasar-dashboard: post-config"
        configure_quasar_dashboard
    fi

    if [[ "$1" == "clean" ]]; then
        cleanup_quasar_dashboard
    fi
fi
