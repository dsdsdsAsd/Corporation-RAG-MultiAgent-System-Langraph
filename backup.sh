#!/bin/bash
# Скрипт автоматического бэкапа для RAG системы

# Конфигурация
BACKUP_DIR="/home/ragapp/backups"
PROJECT_DIR="/home/ragapp/RAG-LANGCHAIN"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=7

# Цвета для вывода
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Функция логирования
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Создать директорию для бэкапов
mkdir -p $BACKUP_DIR

log "Starting backup process..."

# 1. Бэкап данных (документы, векторы)
log "Backing up data directory..."
if tar -czf $BACKUP_DIR/data_$DATE.tar.gz -C $PROJECT_DIR data/ 2>/dev/null; then
    log "Data backup completed: data_$DATE.tar.gz"
else
    error "Data backup failed!"
fi

# 2. Бэкап конфигурации
log "Backing up configuration files..."
if tar -czf $BACKUP_DIR/config_$DATE.tar.gz -C $PROJECT_DIR \
    .env \
    nginx.conf \
    docker-compose.yml \
    Dockerfile \
    requirements.txt 2>/dev/null; then
    log "Configuration backup completed: config_$DATE.tar.gz"
else
    error "Configuration backup failed!"
fi

# 3. Бэкап логов
log "Backing up logs..."
if tar -czf $BACKUP_DIR/logs_$DATE.tar.gz -C $PROJECT_DIR logs/ 2>/dev/null; then
    log "Logs backup completed: logs_$DATE.tar.gz"
else
    warning "Logs backup failed (logs may be empty)"
fi

# 4. Экспорт Docker volumes (Redis data)
log "Backing up Redis data..."
if docker run --rm \
    -v rag-langchain_redis-data:/data \
    -v $BACKUP_DIR:/backup \
    alpine tar -czf /backup/redis_$DATE.tar.gz -C /data . 2>/dev/null; then
    log "Redis backup completed: redis_$DATE.tar.gz"
else
    warning "Redis backup failed (container may not be running)"
fi

# 5. Удалить старые бэкапы
log "Cleaning up old backups (older than $RETENTION_DAYS days)..."
DELETED=$(find $BACKUP_DIR -name "*.tar.gz" -mtime +$RETENTION_DAYS -delete -print | wc -l)
if [ $DELETED -gt 0 ]; then
    log "Deleted $DELETED old backup(s)"
else
    log "No old backups to delete"
fi

# 6. Проверить размер бэкапов
TOTAL_SIZE=$(du -sh $BACKUP_DIR | cut -f1)
log "Total backup size: $TOTAL_SIZE"

# 7. Список последних бэкапов
log "Recent backups:"
ls -lht $BACKUP_DIR/*.tar.gz 2>/dev/null | head -5

log "Backup process completed successfully!"

# Опционально: отправить уведомление
# curl -X POST https://your-webhook-url.com/notify \
#     -H "Content-Type: application/json" \
#     -d "{\"message\": \"RAG backup completed: $DATE\"}"
