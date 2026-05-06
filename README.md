# Cert Expiry Mailer

Cert Expiry Mailer checks a domain's TLS/SSL certificate regularly and sends an email when the certificate expires within the configured reminder window.

## Docker Compose

Create your local configuration:

```powershell
Copy-Item .env.sample .env
```

Edit `.env` and set at least:

- `DOMAIN`
- `SMTP_HOST`
- `SMTP_USER`
- `SMTP_PASSWORD`
- `MAIL_TO`

Start the container:

```powershell
docker compose up -d
```

Test the SMTP configuration by sending a test email:

```powershell
docker compose run --rm cert-expiry-mailer mailertest
```

The default image is:

```text
ghcr.io/g4mm3l/cert-expiry-mailer:latest
```

To pull the latest published image manually:

```powershell
docker compose pull
docker compose up -d
```

For local Compose changes, copy `docker-compose.override.yml.sample` to `docker-compose.override.yml`. The real override file is ignored by git.

## Docker Run

```sh
docker run -d --name cert-expiry-mailer --restart unless-stopped --env-file .env -v cert-expiry-state:/data ghcr.io/g4mm3l/cert-expiry-mailer:latest
```

## Local Build

```powershell
docker build -t cert-expiry-mailer:local .
docker run --rm --env-file .env -v cert-expiry-state:/data cert-expiry-mailer:local
```

## Configuration

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `DOMAIN` | yes | | Domain whose certificate is checked |
| `PORT` | no | `443` | TLS port of the domain |
| `REMINDER_DAYS_BEFORE` | no | `7` | Number of days before expiry when a reminder is sent |
| `CHECK_INTERVAL_HOURS` | no | `24` | Interval between checks |
| `SMTP_HOST` | yes | | SMTP server |
| `SMTP_PORT` | no | `587` | SMTP port |
| `SMTP_USER` | yes | | SMTP user |
| `SMTP_PASSWORD` | yes | | SMTP password or app password |
| `SMTP_USE_TLS` | no | `true` | Enables STARTTLS |
| `MAIL_FROM` | no | `SMTP_USER` | Sender address |
| `MAIL_TO` | yes | | Recipient address |
| `MAIL_REPLY_TO` | no | | Optional Reply-To address |
| `MAIL_SUBJECT_PREFIX` | no | `[Certificate]` | Email subject prefix |
| `STATE_FILE` | no | `/data/state.json` | File used to store reminder state |

## GitHub Container Registry

Published images are available at:

```text
ghcr.io/g4mm3l/cert-expiry-mailer
```

Tags:

- `latest`: latest build from `main`
- `main`: latest build from `main`
- `v1.2.3`: release tag, if published

## License

MIT
