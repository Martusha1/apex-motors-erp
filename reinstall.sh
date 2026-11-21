#!/usr/bin/env zsh
# Drop and recreate the demo database with the Automotive ERP module.
cd "${0:A:h}"
[[ -d /opt/homebrew/opt/postgresql@16/bin ]] && export PATH="/opt/homebrew/opt/postgresql@16/bin:$PATH"
dropdb --if-exists apex_motors
.venv/bin/python odoo/odoo-bin -c odoo.conf -d apex_motors -i automotive_mfg --stop-after-init --log-level=warn
