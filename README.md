# Cert Expiry Mailer

Cert Expiry Mailer checks a domain's TLS/SSL certificate regularly and sends an email when the certificate expires within the configured reminder window.

## Docker Compose

Copy the sample configuration first:

```powershell
Copy-Item .env.sample .env
```

Edit `.env`, then start the container:

```powershell
docker compose up -d
```

By default, `docker-compose.yml` expects an image from GitHub Container Registry:

```text
ghcr.io/g4mm3l/cert-expiry-mailer:latest
```

Set your real image name either directly in `docker-compose.yml` or through an environment variable:

```powershell
$env:CERT_EXPIRY_MAILER_IMAGE="ghcr.io/g4mm3l/cert-expiry-mailer:latest"
docker compose up -d
```

## Docker Run

```powershell
docker run -d `
  --name cert-expiry-mailer `
  --restart unless-stopped `
  --env-file .env `
  -v cert-expiry-state:/data `
  ghcr.io/g4mm3l/cert-expiry-mailer:latest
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
| `MAIL_SUBJECT_PREFIX` | no | `[Certificate]` | Email subject prefix |
| `STATE_FILE` | no | `/data/state.json` | File used to store reminder state |

## GitHub Container Registry

The workflow at `.github/workflows/docker-image.yml` builds and publishes the image automatically to GitHub Container Registry.

Tags:

- Push to `main`: `latest` and `main`
- Git Tag `v1.2.3`: `v1.2.3`

After the first push, you may need to make the package visible in GitHub: Repository -> Packages -> Package -> Package settings -> Visibility.

## Release

```powershell
git tag v1.0.0
git push origin v1.0.0
```
