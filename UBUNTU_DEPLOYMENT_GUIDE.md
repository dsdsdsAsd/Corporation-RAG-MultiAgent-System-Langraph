# 🐧 Полное руководство по развертыванию на Ubuntu

**Версия:** 1.0.0  
**ОС:** Ubuntu 22.04 LTS  
**Дата:** 16.01.2026

---

## 📋 Содержание

1. [Системные требования](#системные-требования)
2. [Подготовка сервера](#подготовка-сервера)
3. [Установка зависимостей](#установка-зависимостей)
4. [Настройка проекта](#настройка-проекта)
5. [Docker развертывание](#docker-развертывание)
6. [Настройка HTTPS](#настройка-https)
7. [Мониторинг и логи](#мониторинг-и-логи)
8. [Резервное копирование](#резервное-копирование)
9. [Troubleshooting](#troubleshooting)

---

## 🖥️ Системные требования

### Минимальные:
- **ОС:** Ubuntu 22.04 LTS (или новее)
- **RAM:** 4GB (рекомендуется 8GB)
- **CPU:** 2 cores (рекомендуется 4 cores)
- **Диск:** 20GB свободного места (SSD рекомендуется)
- **Сеть:** Статический IP или доменное имя

### Рекомендуемые для продакшн:
- **RAM:** 16GB
- **CPU:** 8 cores
- **Диск:** 100GB SSD
- **Сеть:** 100 Mbps+

---

## 🔧 Подготовка сервера

### 1. Обновление системы

```bash
# Обновить пакеты
sudo apt update && sudo apt upgrade -y

# Установить базовые утилиты
sudo apt install -y curl wget git vim htop net-tools ufw

# Настроить timezone
sudo timedatectl set-timezone Europe/Moscow

# Проверить
date
```

### 2. Настройка firewall

```bash
# Включить UFW
sudo ufw enable

# Разрешить SSH
sudo ufw allow 22/tcp

# Разрешить HTTP и HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Проверить статус
sudo ufw status
```

### 3. Создание пользователя для приложения

```bash
# Создать пользователя
sudo adduser ragapp
sudo usermod -aG sudo ragapp
sudo usermod -aG docker ragapp

# Переключиться на нового пользователя
su - ragapp
```

---

## 📦 Установка зависимостей

### 1. Установка Docker

```bash
# Удалить старые версии (если есть)
sudo apt remove docker docker-engine docker.io containerd runc

# Установить зависимости
sudo apt install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Добавить GPG ключ Docker
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
    sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Добавить репозиторий
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установить Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Проверить установку
docker --version
docker compose version

# Добавить текущего пользователя в группу docker
sudo usermod -aG docker $USER
newgrp docker

# Проверить работу
docker run hello-world
```

### 2. Установка Git

```bash
# Установить Git
sudo apt install -y git

# Настроить Git
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Проверить
git --version
```

---

## 🚀 Настройка проекта

### 1. Клонирование репозитория

```bash
# Перейти в домашнюю директорию
cd ~

# Клонировать проект
git clone https://github.com/yourusername/RAG-LANGCHAIN.git
cd RAG-LANGCHAIN

# Или скопировать с локальной машины через SCP
# scp -r "C:\Users\10\Desktop\RAG LANGCHAIN" user@server:~/RAG-LANGCHAIN
```

### 2. Настройка переменных окружения

```bash
# Скопировать пример
cp .env.example .env

# Отредактировать .env
nano .env
```

**Важные переменные в `.env`:**

```bash
# OpenAI API
OPENAI_API_KEY=sk-your-key-here

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key-here
SUPABASE_SERVICE_KEY=your-service-key-here

# Database
DATABASE_URL=postgresql://user:password@supabase-host:5432/postgres

# Application
ENVIRONMENT=production
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO

# Security
SECRET_KEY=$(openssl rand -hex 32)
CORS_ORIGINS=https://yourdomain.com

# LLM Settings
LLM_MODEL=gpt-4o-mini
TEMPERATURE=0.7
MAX_TOKENS=2000

# Chunking
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

### 3. Создание структуры директорий

```bash
# Создать необходимые директории
mkdir -p data/documents
mkdir -p logs
mkdir -p backups

# Установить права
chmod 755 data logs backups
```

---

## 🐳 Docker развертывание

### 1. Создание Dockerfile

Создайте `Dockerfile` в корне проекта:

```dockerfile
# Dockerfile
FROM python:3.11-slim

# Установить системные зависимости
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Создать рабочую директорию
WORKDIR /app

# Скопировать requirements
COPY requirements.txt .

# Установить Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Скопировать код приложения
COPY backend ./backend
COPY frontend ./frontend
COPY .env .

# Создать директории для данных
RUN mkdir -p data/documents logs

# Открыть порт
EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Запустить приложение
CMD ["uvicorn", "backend.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. Создание docker-compose.yml

```yaml
# docker-compose.yml
version: '3.8'

services:
  # Backend API
  backend:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: rag-backend
    restart: unless-stopped
    ports:
      - "8000:8000"
    env_file:
      - .env
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    networks:
      - rag-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    depends_on:
      - redis

  # Redis для кэширования (опционально, для будущих улучшений)
  redis:
    image: redis:7-alpine
    container_name: rag-redis
    restart: unless-stopped
    ports:
      - "6379:6379"
    volumes:
      - redis-data:/data
    networks:
      - rag-network
    command: redis-server --appendonly yes

  # Nginx reverse proxy
  nginx:
    image: nginx:alpine
    container_name: rag-nginx
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
      - ./frontend:/usr/share/nginx/html:ro
    networks:
      - rag-network
    depends_on:
      - backend

networks:
  rag-network:
    driver: bridge

volumes:
  redis-data:
```

### 3. Создание nginx.conf

```nginx
# nginx.conf
events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # Логирование
    access_log /var/log/nginx/access.log;
    error_log /var/log/nginx/error.log;

    # Оптимизация
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;

    # Gzip сжатие
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/json application/javascript application/xml+rss;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;

    # Upstream для backend
    upstream backend {
        server backend:8000;
    }

    # HTTP сервер (редирект на HTTPS)
    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;

        location /.well-known/acme-challenge/ {
            root /var/www/certbot;
        }

        location / {
            return 301 https://$host$request_uri;
        }
    }

    # HTTPS сервер
    server {
        listen 443 ssl http2;
        server_name yourdomain.com www.yourdomain.com;

        # SSL сертификаты
        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;

        # SSL настройки
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;
        ssl_prefer_server_ciphers on;

        # Frontend (статика)
        location / {
            root /usr/share/nginx/html;
            index index.html;
            try_files $uri $uri/ /index.html;
        }

        # Backend API
        location /api/ {
            limit_req zone=api_limit burst=20 nodelay;
            
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_cache_bypass $http_upgrade;
            
            # Таймауты для SSE
            proxy_read_timeout 300s;
            proxy_connect_timeout 75s;
        }

        # Health check
        location /health {
            proxy_pass http://backend/health;
            access_log off;
        }
    }
}
```

### 4. Запуск приложения

```bash
# Собрать образы
docker compose build

# Запустить в фоновом режиме
docker compose up -d

# Проверить статус
docker compose ps

# Посмотреть логи
docker compose logs -f backend

# Остановить
docker compose down

# Перезапустить
docker compose restart
```

---

## 🔒 Настройка HTTPS

### Вариант 1: Let's Encrypt (рекомендуется)

```bash
# Установить Certbot
sudo apt install -y certbot

# Получить сертификат
sudo certbot certonly --standalone \
    -d yourdomain.com \
    -d www.yourdomain.com \
    --email your@email.com \
    --agree-tos

# Скопировать сертификаты
sudo mkdir -p ssl
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem ssl/
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem ssl/

# Настроить автообновление
sudo crontab -e
# Добавить строку:
0 0 1 * * certbot renew --quiet && docker compose restart nginx
```

### Вариант 2: Самоподписанный сертификат (для тестирования)

```bash
# Создать директорию
mkdir -p ssl

# Сгенерировать сертификат
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout ssl/privkey.pem \
    -out ssl/fullchain.pem \
    -subj "/C=RU/ST=Moscow/L=Moscow/O=YourCompany/CN=yourdomain.com"
```

---

## 📊 Мониторинг и логи

### 1. Просмотр логов

```bash
# Логи всех сервисов
docker compose logs -f

# Логи только backend
docker compose logs -f backend

# Логи с временными метками
docker compose logs -f --timestamps backend

# Последние 100 строк
docker compose logs --tail=100 backend
```

### 2. Мониторинг ресурсов

```bash
# Статистика контейнеров
docker stats

# Использование диска
docker system df

# Информация о контейнере
docker inspect rag-backend
```

### 3. Настройка systemd service (автозапуск)

```bash
# Создать systemd service
sudo nano /etc/systemd/system/rag-app.service
```

```ini
[Unit]
Description=RAG Application
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/ragapp/RAG-LANGCHAIN
ExecStart=/usr/bin/docker compose up -d
ExecStop=/usr/bin/docker compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

```bash
# Включить и запустить
sudo systemctl enable rag-app.service
sudo systemctl start rag-app.service

# Проверить статус
sudo systemctl status rag-app.service
```

---

## 💾 Резервное копирование

### 1. Скрипт бэкапа

Создайте `backup.sh`:

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/home/ragapp/backups"
DATE=$(date +%Y%m%d_%H%M%S)
PROJECT_DIR="/home/ragapp/RAG-LANGCHAIN"

# Создать директорию для бэкапов
mkdir -p $BACKUP_DIR

# Бэкап данных
tar -czf $BACKUP_DIR/data_$DATE.tar.gz -C $PROJECT_DIR data/

# Бэкап конфигурации
tar -czf $BACKUP_DIR/config_$DATE.tar.gz -C $PROJECT_DIR .env nginx.conf docker-compose.yml

# Удалить старые бэкапы (старше 7 дней)
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
```

```bash
# Сделать исполняемым
chmod +x backup.sh

# Добавить в cron (каждый день в 2:00)
crontab -e
# Добавить:
0 2 * * * /home/ragapp/RAG-LANGCHAIN/backup.sh >> /home/ragapp/logs/backup.log 2>&1
```

### 2. Восстановление из бэкапа

```bash
# Остановить приложение
docker compose down

# Восстановить данные
tar -xzf backups/data_20260116_020000.tar.gz -C .

# Восстановить конфигурацию
tar -xzf backups/config_20260116_020000.tar.gz -C .

# Запустить приложение
docker compose up -d
```

---

## 🔍 Troubleshooting

### Проблема: Контейнер не запускается

```bash
# Проверить логи
docker compose logs backend

# Проверить конфигурацию
docker compose config

# Пересобрать образ
docker compose build --no-cache backend
docker compose up -d
```

### Проблема: Ошибка подключения к БД

```bash
# Проверить переменные окружения
docker compose exec backend env | grep DATABASE

# Проверить сетевое подключение
docker compose exec backend ping supabase-host

# Проверить доступность порта
nc -zv supabase-host 5432
```

### Проблема: Высокое использование памяти

```bash
# Проверить использование
docker stats

# Ограничить память для контейнера (в docker-compose.yml)
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 2G
```

### Проблема: SSL сертификат не работает

```bash
# Проверить сертификаты
openssl x509 -in ssl/fullchain.pem -text -noout

# Проверить конфигурацию nginx
docker compose exec nginx nginx -t

# Перезапустить nginx
docker compose restart nginx
```

---

## ✅ Чеклист развертывания

- [ ] Сервер подготовлен (Ubuntu 22.04+)
- [ ] Docker и Docker Compose установлены
- [ ] Firewall настроен (UFW)
- [ ] Проект склонирован
- [ ] `.env` файл настроен
- [ ] Dockerfile создан
- [ ] docker-compose.yml создан
- [ ] nginx.conf создан
- [ ] SSL сертификаты получены
- [ ] Приложение запущено (`docker compose up -d`)
- [ ] Health check проходит (`curl http://localhost:8000/health`)
- [ ] Frontend доступен (https://yourdomain.com)
- [ ] API работает (https://yourdomain.com/api/...)
- [ ] Systemd service настроен
- [ ] Бэкапы настроены (cron)
- [ ] Мониторинг настроен
- [ ] Логи проверены

---

## 📚 Полезные команды

```bash
# Перезапустить все сервисы
docker compose restart

# Обновить код без пересборки
docker compose up -d --force-recreate

# Посмотреть использование ресурсов
docker stats

# Очистить неиспользуемые образы
docker system prune -a

# Экспортировать логи
docker compose logs > logs/app_$(date +%Y%m%d).log

# Проверить открытые порты
sudo netstat -tulpn | grep LISTEN
```

---

**Готово!** Ваша RAG система развернута на Ubuntu и готова к использованию! 🚀
