# Deploying Universta on DigitalOcean

One Droplet runs everything with Docker Compose. Caddy is the only door to the internet and gets the HTTPS certificates by itself.

```
                    internet
                        |  80 / 443
                     [ Caddy ]  ---- https://example.com       --> web      (Next.js website)
                                '--- https://cms.example.com   --> directus (the CMS, Visual Editor)
   inside the Docker network only (no public address):
     web --> api (FastAPI) --> db (PostgreSQL) <-- directus --> redis (cache, rate limits)
```

| What | Public? | Why |
|---|---|---|
| Website `https://DOMAIN` | yes | visitors |
| CMS `https://cms.DOMAIN` | yes (can be limited to your office, see `Caddyfile`) | editors sign in here |
| FastAPI | **no** | only the website and Directus use it; the browser never calls it |
| PostgreSQL, Redis | **no** | |

## What you need before you start
1. A **domain** you can edit DNS for (called `DOMAIN` below).
2. A **DigitalOcean account** (a card, and an SSH key added under Settings, Security).
3. An **SMTP account** to send email (invitations, password reset, and every notification is also emailed). Any provider works; it is only five values in `.env`.
4. Optional: a **DigitalOcean Space** for uploaded images (otherwise they stay on the Droplet's disk).

## 1. Create the Droplet
* Image **Ubuntu 24.04 LTS**, plan **4 GB RAM / 2 vCPU** (about 24 USD / month). 2 GB can run the site but the first build may run out of memory.
* Enable **Backups** (+20 %) and **Monitoring**. Add your SSH key. Choose the region closest to your visitors.
* Note the IP address.

## 2. DNS
Create three **A records** that point to the Droplet's IP: `DOMAIN`, `www.DOMAIN`, `cms.DOMAIN`. Wait until `ping cms.DOMAIN` shows the IP. (Caddy cannot get certificates before this.)

## 3. Prepare the server (once)
```bash
ssh root@<ip>
adduser deploy && usermod -aG sudo deploy          # work as "deploy" from now on
rsync --archive --chown=deploy:deploy ~/.ssh /home/deploy
# firewall: only SSH and the web
ufw allow OpenSSH && ufw allow 80,443/tcp && ufw allow 443/udp && ufw --force enable
# Docker (official script) and automatic security updates
curl -fsSL https://get.docker.com | sh && usermod -aG docker deploy
apt-get install -y unattended-upgrades fail2ban && dpkg-reconfigure -plow unattended-upgrades
# 2 GB swap so the first build cannot run out of memory
fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile && echo '/swapfile none swap sw 0 0' >> /etc/fstab
```
Log in again as `deploy`. Optionally disable password and root SSH login (`PermitRootLogin no`, `PasswordAuthentication no` in `/etc/ssh/sshd_config`).

## 4. Get the code
```bash
sudo mkdir -p /opt/universta && sudo chown deploy /opt/universta
# sparse + partial clone: leaves out backend/dev/ (data spreadsheets, crawlers, loader scripts; about 430 MB that production never uses)
git clone --filter=blob:none --no-checkout <your repository> /opt/universta   # a private repository needs a deploy key
cd /opt/universta
git sparse-checkout set --no-cone '/*' '!/backend/dev/'
git checkout main
cd deploy
```

`git pull` keeps honouring the sparse rules, so `backend/dev/` never appears on the server. Run loaders and tools from your own computer, not the Droplet.

## 5. Settings
```bash
./init_env.sh example.com you@example.com   # creates .env with fresh random secrets
nano .env                                   # DIRECTUS_ADMIN_*, SMTP_*, (SPACES_*)
```
`.env` is never committed. **Keep a copy in your password manager**: the secrets cannot be recovered from the server's database.

## 6. First start (database only)
```bash
docker compose -f docker-compose.prod.yml up -d db redis
```

## 7. Put your content in
The CMS configuration (collections, fields, roles, dashboards) and your content live in the database, so the first deployment **restores a dump of your development database**:
```bash
# on your own computer, from the project folder:
docker compose -f backend/docker-compose.yml exec -T db pg_dump -U abroad -d abroad -Fc > abroad.dump
scp abroad.dump deploy@<ip>:/opt/universta/deploy/

# on the Droplet:
cd /opt/universta/deploy && ./restore.sh abroad.dump
```
(An empty database is not a supported starting point: Directus would not know your tables. Use the dump.)

**Uploaded files.** The CMS images and the logo are not in the database; they sit in the Docker volume `uploads` of your development Directus. Without them the restored CMS shows broken images. Skip this step if the files are already in a DigitalOcean Space.
```bash
# on your own computer (check the volume name first: docker volume ls; it is <folder>_uploads, e.g. backend_uploads)
docker run --rm -v backend_uploads:/u -v "$PWD":/out alpine tar czf /out/uploads.tgz -C /u .
scp uploads.tgz deploy@<ip>:/opt/universta/deploy/

# on the Droplet (the prod volume is universta_uploads; Directus runs as user 1000)
docker volume create universta_uploads
docker run --rm -v universta_uploads:/u -v "$PWD":/in alpine sh -c 'tar xzf /in/uploads.tgz -C /u && chown -R 1000:1000 /u'
```

## 8. Start everything
```bash
docker compose -f docker-compose.prod.yml up -d --build      # first build: about 5-10 minutes
docker compose -f docker-compose.prod.yml ps                  # all "healthy" / "running"
```
The `migrate` step brings the application tables to the current version on every start.

## 9. Production settings in the CMS
The dump carries your development settings (addresses, preview URLs). These scripts are safe to repeat; they apply the production addresses and rebuild the flows. `DIRECTUS_ADMIN_EMAIL` / `DIRECTUS_ADMIN_PASSWORD` in `.env` must be a real administrator of the restored CMS.
```bash
T="docker compose -f docker-compose.prod.yml run --rm tools python"
$T directus_setup/02_permissions.py
$T directus_setup/03_editor_ui.py
$T directus_setup/04_preview.py         # Visual Editor opens https://DOMAIN/api/draft
$T directus_setup/06_flows.py
```
Then **set new passwords** for everyone who exists in the dump (development passwords must not survive):
```bash
docker compose -f docker-compose.prod.yml exec directus npx directus users passwd --email you@example.com --password '<long random password>'
```
and, in the CMS under Settings, turn on **two-factor authentication** for the Administrator and Reviewer policies.

## 10. Check it works
- [ ] `https://DOMAIN` and `https://cms.DOMAIN` open with a valid certificate; `http://` and `www` redirect.
- [ ] You can sign in to the CMS; the left bar and login page show the Universta theme.
- [ ] Visual Editor: the site opens inside the CMS and a click on a text opens its editor.
- [ ] Edit a published text: the site shows it within seconds (cache flow).
- [ ] Send a test invitation or password reset to yourself (SMTP works).
- [ ] Upload an image (storage works).
- [ ] Submit an enquiry through the site: a notification appears for reviewers within a minute.
- [ ] `./backup.sh` creates a dump in `deploy/backups/`; test a restore on a scratch machine once.
- [ ] `curl -I https://cms.DOMAIN/server/info` is fine, but `https://DOMAIN:8000`, `:5432`, `:6379` must NOT answer (they are private).

## 11. Backups
```bash
crontab -e
15 2 * * * /opt/universta/deploy/backup.sh >> /var/log/universta-backup.log 2>&1
```
Dumps are kept 14 days (`BACKUP_KEEP_DAYS`) in `deploy/backups/`; set `BACKUP_S3_BUCKET` to copy them to a Space as well (install `awscli`). The Droplet backup option is a second, independent safety net. **A backup you have never restored is not a backup:** try `restore.sh` once on a spare Droplet.

## 12. Updating
```bash
cd /opt/universta && git pull
cd deploy && docker compose -f docker-compose.prod.yml up -d --build    # migrations run automatically
```
Rollback: `git checkout <previous commit>` and run the same command (restore a database dump only if a migration has to be undone: `docker compose ... run --rm migrate alembic downgrade -1`).

## Everyday commands
```bash
docker compose -f docker-compose.prod.yml logs -f --tail=100 web     # or api, directus, caddy, db
docker compose -f docker-compose.prod.yml restart directus
docker compose -f docker-compose.prod.yml ps
df -h && docker system df                                            # disk
```

## Good to know
* **Changing the domain** needs a rebuild of `web` (`--build`): the CMS address is written into the website's browser code.
* **CMS only for your office:** uncomment the two lines in `Caddyfile` (`@outside ...`) and list your IP addresses.
* **Keeping the website on Vercel** instead is possible but needs the API reachable from Vercel, which this stack deliberately avoids (the API has no public address). Ask before going that way.
* Spam protection on the enquiry form is a hidden field only. If bots become a problem, add rate limiting in `Caddyfile` or Cloudflare in front.
