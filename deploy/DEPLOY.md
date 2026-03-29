# Production Deployment

## 1. Install system packages

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx
```

## 2. Upload the project

Put the repository in:

```bash
/opt/Facereco_Client
```

## 3. Install Python dependencies

```bash
cd /opt/Facereco_Client
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 4. Configure the environment

```bash
cp .env.example .env
```

Edit `.env` and set at least:

- `SECRET_KEY`
- `ADMIN_PASSWORD`
- `CORS_ALLOW_ORIGINS`

## 5. Install the service

```bash
sudo cp deploy/facereco.service /etc/systemd/system/facereco.service
sudo systemctl daemon-reload
sudo systemctl enable facereco
sudo systemctl start facereco
```

## 6. Install Nginx

```bash
sudo cp deploy/nginx.conf /etc/nginx/sites-available/facereco
sudo ln -sf /etc/nginx/sites-available/facereco /etc/nginx/sites-enabled/facereco
sudo nginx -t
sudo systemctl restart nginx
```

## 7. Verify

```bash
curl http://127.0.0.1:8000/healthz
curl http://127.0.0.1:8000/docs
```
