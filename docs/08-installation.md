# 8. Installation and Operations

## 8.1 Quick start (macOS with Homebrew)

```bash
git clone https://github.com/Martusha1/apex-motors-erp.git
cd apex-motors-erp
./setup.sh        # installs PostgreSQL 16 + Python 3.12, downloads Odoo 18, creates the venv and odoo.conf
./reinstall.sh    # creates the database "apex_motors" and installs the module with demo data (~3 min)
./start.sh        # http://localhost:8069  - login admin / admin
```

`setup.sh` is safe to re-run. The Odoo source (`odoo/`), the virtualenv (`.venv/`) and
`odoo.conf` are generated locally and are **not** committed.

## 8.2 Linux (Ubuntu 24.04) / on-premise server

```bash
sudo apt install -y postgresql python3.12-venv python3.12-dev build-essential \
     libxml2-dev libxslt1-dev libldap2-dev libsasl2-dev libpq-dev git
sudo -u postgres createuser -s $USER
./setup.sh          # skips Homebrew on Linux
./reinstall.sh
```

For production, run Odoo under systemd behind nginx with TLS, set `proxy_mode = True`, use
strong admin and database passwords, and set `list_db = False`.

## 8.3 Installing the module on an existing Odoo 18

1. Copy `custom_addons/automotive_mfg` into a folder on the server's `addons_path`.
2. *Apps → Update Apps List*, search **Automotive Manufacturing ERP**, then *Install*.
3. **Note:** the post-install hook loads the Apex Motors demo company and transactions. Install
   it on a fresh database, not a live company database.

On **Odoo.sh**, push the repository (module at the repo root or in a submodule) to a branch.
Odoo.sh builds the branch automatically.

## 8.4 Scripts

| Script | What it does |
|---|---|
| `setup.sh` | One-time environment setup |
| `reinstall.sh` | Drops and recreates the `apex_motors` database with all demo data |
| `start.sh` | Starts the server on port 8069 |
| `integrations/hybrid_sync/plant_to_cloud_sync.py` | Hybrid sync job (see [06-integrations.md](06-integrations.md)) |
| `integrations/dealer_api/dms_client.py` | Example REST client |

## 8.5 Troubleshooting

| Symptom | Fix |
|---|---|
| `could not connect to server` | `brew services start postgresql@16` |
| Blank page right after start | The first load compiles web assets; wait a few seconds and reload |
| `ModuleNotFoundError` on start | Re-run `./setup.sh` to (re)install Python requirements |
| API returns 401 | Create an API key for the user and send `Authorization: Bearer <key>` |
| Port 8069 in use | Stop the other Odoo process or change `http_port` in `odoo.conf` |
