#!/usr/bin/env zsh
# Start the Apex Motors Odoo server on http://localhost:8069 (login: admin / admin)
cd "${0:A:h}"
[[ -d /opt/homebrew/opt/postgresql@16/bin ]] && export PATH="/opt/homebrew/opt/postgresql@16/bin:$PATH"
exec .venv/bin/python odoo/odoo-bin -c odoo.conf -d apex_motors --db-filter='^apex_motors$'
