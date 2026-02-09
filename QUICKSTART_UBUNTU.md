# 🚀 Быстрый старт на Ubuntu

## За 5 минут до запуска

### 1. Подготовка (1 минута)

```bash
# Обновить систему
sudo apt update && sudo apt upgrade -y

# Установить Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
newgrp docker
```

### 2. Настройка проекта (2 минуты)

```bash
# Клонировать или скопировать проект
cd ~
# Если есть Git:
git clone <your-repo-url> RAG-LANGCHAIN
# Или скопировать через SCP с Windows:
# scp -r "C:\Users\10\Desktop\RAG LANGCHAIN" user@ubuntu-server:~/RAG-LANGCHAIN

cd RAG-LANGCHAIN

# Настроить .env
cp .env.example .env
nano .env  # Заполнить OPENAI_API_KEY и SUPABASE_* ключи
```

### 3. Запуск (2 минуты)

```bash
# Запустить все сервисы
docker compose up -d

# Проверить статус
docker compose ps

# Посмотреть логи
docker compose logs -f backend
```

### 4. Проверка

```bash
# Проверить health check
curl http://localhost:8000/health

# Открыть в браузере
# http://your-server-ip:8000
```

---

## Минимальная конфигурация .env

```bash
# OpenAI
OPENAI_API_KEY=sk-your-key-here

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key

# Database
DATABASE_URL=postgresql://postgres:password@db.your-project.supabase.co:5432/postgres

# App
ENVIRONMENT=production
SECRET_KEY=$(openssl rand -hex 32)
```

---

## Полезные команды

```bash
# Перезапустить
docker compose restart

# Остановить
docker compose down

# Посмотреть логи
docker compose logs -f

# Обновить код
git pull
docker compose up -d --build

# Бэкап
./backup.sh
```

---

## Troubleshooting

**Проблема:** Порт 8000 занят
```bash
sudo lsof -i :8000
sudo kill -9 <PID>
```

**Проблема:** Не хватает памяти
```bash
# Увеличить swap
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

**Проблема:** Docker не запускается
```bash
sudo systemctl start docker
sudo systemctl enable docker
```

---

## Следующие шаги

1. ✅ Настроить HTTPS (см. `UBUNTU_DEPLOYMENT_GUIDE.md`)
2. ✅ Настроить автобэкапы (`crontab -e`)
3. ✅ Настроить мониторинг
4. ✅ Оптимизировать производительность (см. `IMPROVEMENTS_ROADMAP.md`)

---

**Готово!** Ваша RAG система запущена! 🎉

Полная документация: `UBUNTU_DEPLOYMENT_GUIDE.md`
