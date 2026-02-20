# 🚀 Guía de Deployment - Puesta en Producción

## Checklist Pre-Producción

### ✅ Configuración Base
- [ ] Actualizar credenciales operador en `operators.py`
- [ ] Verificar URL de API del operador
- [ ] Configurar operador backup (opcional pero recomendado)
- [ ] Ajustar `MAX_SMS_POR_MINUTO` según límites operador

### ✅ Base de Datos
- [ ] Cambiar a PostgreSQL si es para muchos SMS
- [ ] Configurar backups automáticos
- [ ] Verificar permisos de lectura/escritura

### ✅ Seguridad
- [ ] No commitear credenciales en git
- [ ] Usar variables de entorno
- [ ] Habilitar HTTPS (proxy/nginx)
- [ ] Configurar firewall

### ✅ Monitoreo
- [ ] Configurar alertas de tasa de error
- [ ] Revisar logs regularmente
- [ ] Monitorear espacio en disco
- [ ] Monitorear memoria/CPU

### ✅ Testing
- [ ] Ejecutar `python test_sistema.py`
- [ ] Enviar SMS de prueba manual
- [ ] Probar cada endpoint de API
- [ ] Verificar webhooks

---

## Deployment Local (Desarrollo)

### 1. Setup inicial
```bash
# Clonar/descargar proyecto
cd GoleadorSmsMarketing

# Instalar dependencias
pip install -r requirements_nuevo.txt

# Ejecutar pruebas
python test_sistema.py

# Iniciar servidor
python app.py
```

**Resultado:** http://localhost:5000

---

## Deployment en Servidor Linux

### 1. Preparar servidor
```bash
# SSH al servidor
ssh usuario@192.168.1.100

# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Python 3.8+
sudo apt install python3 python3-pip git -y

# Crear carpeta de aplicación
mkdir -p /opt/sms-marketing
cd /opt/sms-marketing
```

### 2. Descargar aplicación
```bash
# Opción A: Git
git clone https://github.com/tu-usuario/goleador-sms.git .

# Opción B: Copiar archivos
scp -r GoleadorSmsMarketing/* usuario@192.168.1.100:/opt/sms-marketing/
```

### 3. Instalar dependencias
```bash
pip3 install -r requirements_nuevo.txt
```

### 4. Configurar variables de entorno
```bash
# Crear archivo .env
cat > .env << EOF
AMBIENTE=produccion
SMS_DB_PATH=/opt/sms-marketing/sms_marketing.db
MAX_SMS_POR_MINUTO=150
TIMEOUT_API_SEGUNDOS=15
HABILITAR_WEBHOOKS=True
LOG_FILE=/var/log/sms-marketing.log
EOF
```

### 5. Crear servicio systemd (para auto-start)
```bash
sudo cat > /etc/systemd/system/sms-marketing.service << EOF
[Unit]
Description=SMS Marketing API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/sms-marketing
Environment="PATH=/usr/local/bin:/usr/bin:/bin"
EnvironmentFile=/opt/sms-marketing/.env
ExecStart=/usr/bin/python3 /opt/sms-marketing/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
```

### 6. Habilitar y iniciar servicio
```bash
sudo systemctl daemon-reload
sudo systemctl enable sms-marketing
sudo systemctl start sms-marketing

# Verificar estado
sudo systemctl status sms-marketing
```

---

## Deployment con Docker

### 1. Crear Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements_nuevo.txt .
RUN pip install --no-cache-dir -r requirements_nuevo.txt

COPY . .

ENV AMBIENTE=produccion
ENV MAX_SMS_POR_MINUTO=150

EXPOSE 5000

CMD ["python", "app.py"]
```

### 2. Crear docker-compose.yml
```yaml
version: '3.8'

services:
  sms-api:
    build: .
    ports:
      - "5000:5000"
    environment:
      - AMBIENTE=produccion
      - MAX_SMS_POR_MINUTO=150
      - HABILITAR_WEBHOOKS=True
    volumes:
      - ./sms_marketing.db:/app/sms_marketing.db
      - ./sms_marketing.log:/app/sms_marketing.log
    restart: always

  postgres:
    image: postgres:13
    environment:
      POSTGRES_DB: sms_marketing
      POSTGRES_USER: sms_user
      POSTGRES_PASSWORD: contraseña_segura
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always

volumes:
  postgres_data:
```

### 3. Ejecutar con Docker Compose
```bash
docker-compose up -d
```

---

## Deployment con Nginx (Reverse Proxy)

### 1. Instalar Nginx
```bash
sudo apt install nginx -y
```

### 2. Configurar Nginx
```bash
sudo cat > /etc/nginx/sites-available/sms-marketing << EOF
upstream sms_api {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name tu-dominio.com;

    # Redirigir HTTP a HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name tu-dominio.com;

    ssl_certificate /etc/letsencrypt/live/tu-dominio.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tu-dominio.com/privkey.pem;

    # Seguridad
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    client_max_body_size 100M;

    location / {
        proxy_pass http://sms_api;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF
```

### 3. Habilitar sitio
```bash
sudo ln -s /etc/nginx/sites-available/sms-marketing /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 4. SSL con Let's Encrypt
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot certonly --nginx -d tu-dominio.com
```

---

## Deployment en Heroku

### 1. Crear Procfile
```
web: python app.py
```

### 2. Crear runtime.txt
```
python-3.9.12
```

### 3. Crear Heroku app
```bash
heroku login
heroku create tu-app-sms
```

### 4. Configurar variables
```bash
heroku config:set AMBIENTE=produccion
heroku config:set MAX_SMS_POR_MINUTO=100
heroku config:set HABILITAR_WEBHOOKS=True
```

### 5. Desplegar
```bash
git push heroku main
```

---

## Deployment en AWS EC2

### 1. Crear instancia EC2
```bash
# Desde AWS Console
# - AMI: Ubuntu 20.04 LTS
# - Tipo: t3.small (mínimo)
# - Security Group: Abrir puertos 22, 80, 443
```

### 2. SSH a la instancia
```bash
ssh -i tu-key.pem ubuntu@tu-instancia.ec2.amazonaws.com
```

### 3. Seguir pasos de "Deployment en Servidor Linux"

### 4. (Opcional) Usar S3 para backups
```bash
# Instalar AWS CLI
pip install awscli

# Configurar credenciales
aws configure

# Script de backup
#!/bin/bash
aws s3 cp /opt/sms-marketing/sms_marketing.db \
  s3://tu-bucket/backups/sms_marketing_$(date +%Y%m%d_%H%M%S).db
```

---

## Monitoreo en Producción

### 1. Revisar logs
```bash
# En servidor
tail -f /var/log/sms-marketing.log

# Con Docker
docker-compose logs -f sms-api
```

### 2. Verificar salud del sistema
```bash
curl https://tu-dominio.com/monitor/salud
```

### 3. Configurar alertas (ejemplo con cron)
```bash
# Crear script de alerta
cat > /opt/sms-marketing/check_health.sh << 'EOF'
#!/bin/bash
SALUD=$(curl -s http://127.0.0.1:5000/monitor/salud)
PROBLEMAS=$(echo $SALUD | jq '.hay_alertas')

if [ "$PROBLEMAS" = "true" ]; then
    echo "ALERTA: Problemas en SMS Marketing" | \
    mail -s "SMS Marketing Alerta" admin@tu-dominio.com
fi
EOF

# Hacer ejecutable y agregar a cron
chmod +x /opt/sms-marketing/check_health.sh
(crontab -l 2>/dev/null; echo "*/5 * * * * /opt/sms-marketing/check_health.sh") | crontab -
```

### 4. Backup automático (cron)
```bash
(crontab -l 2>/dev/null; echo "0 2 * * * cp /opt/sms-marketing/sms_marketing.db /backup/sms_marketing_\$(date +\%Y\%m\%d).db") | crontab -
```

---

## Scaling en Producción

### Opción 1: Múltiples Workers (Procesos)
```bash
# Usar Gunicorn en lugar de Flask dev server
pip install gunicorn

# Ejecutar con múltiples workers
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Opción 2: Redis para Queue
```bash
# Instalar Redis
sudo apt install redis-server -y

# Modificar sender.py para usar Redis Queue (RQ)
pip install rq redis
```

### Opción 3: Load Balancer
```
Usuario
  ├─→ Nginx (Load Balancer)
  │    ├─→ Servidor 1 (Puerto 5000)
  │    ├─→ Servidor 2 (Puerto 5001)
  │    └─→ Servidor 3 (Puerto 5002)
  │
  └─→ PostgreSQL compartido
  └─→ Redis compartido
```

---

## Checklist Final Pre-Producción

- [ ] Credenciales operador configuradas
- [ ] Base de datos probada
- [ ] HTTPS habilitado
- [ ] Backups configurados
- [ ] Monitoreo en funcionamiento
- [ ] Logs siendo generados
- [ ] Alertas configuradas
- [ ] DNS apuntando a servidor
- [ ] Webhooks del operador funcionando
- [ ] SMS de prueba llegando
- [ ] Dashboard accesible
- [ ] Rate limiting ajustado
- [ ] Rate limiter global funcionando

---

## Problemas Comunes en Producción

### Puerto 5000 ya en uso
```bash
# Encontrar proceso
lsof -i :5000

# Usar otro puerto
export PORT=8000
python app.py
```

### Base de datos bloqueada
```bash
# Usar PostgreSQL en lugar de SQLite
# Editar database.py para usar PostgreSQL
```

### Memoria agotada
```bash
# Aumentar memoria de la máquina
# O limitar SMS pendientes a procesar:
# Editar sender.py: limit=20 (reducir)
```

### Operador no responde
```bash
# Verificar configuración en operators.py
# Habilitar operador backup
# Revisar logs: tail -f sms_marketing.log
```

---

## Actualizaciones en Producción

### 1. Hacer backup
```bash
cp sms_marketing.db sms_marketing.db.backup
```

### 2. Descargar cambios
```bash
git pull origin main
```

### 3. Instalar dependencias nuevas
```bash
pip install -r requirements_nuevo.txt
```

### 4. Reiniciar servicio
```bash
sudo systemctl restart sms-marketing
```

### 5. Verificar
```bash
curl https://tu-dominio.com/monitor/salud
```

---

## Conclusión

Tu sistema está diseñado para ser robusto y escalable. Elige el método de deployment que mejor se adapte a tu infraestructura.

**Recomendación:** Docker + Nginx + PostgreSQL para máxima confiabilidad.

🎉 **¡Listo para producción!**
