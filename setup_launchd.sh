#!/bin/bash

# ===========================================
# Скрипт установки launchd для автозапуска
# ===========================================

PROJECT_DIR="$HOME/Documents/rag-search-bot"
LAUNCHD_DIR="$HOME/Library/LaunchAgents"

echo "🔧 Настройка автозапуска бота на macOS..."

# Создаем директорию launchd если нет
mkdir -p "$LAUNCHD_DIR"

# Копируем plist файлы
cp "$PROJECT_DIR/.launchd/com.ragsearchbot.bot.plist" "$LAUNCHD_DIR/"
cp "$PROJECT_DIR/.launchd/com.ragsearchbot.monitor.plist" "$LAUNCHD_DIR/"

# Загружаем сервисы
echo "📦 Загрузка сервисов launchd..."
launchctl unload "$LAUNCHD_DIR/com.ragsearchbot.bot.plist" 2>/dev/null
launchctl load "$LAUNCHD_DIR/com.ragsearchbot.bot.plist"

launchctl unload "$LAUNCHD_DIR/com.ragsearchbot.monitor.plist" 2>/dev/null
launchctl load "$LAUNCHD_DIR/com.ragsearchbot.monitor.plist"

# Проверка
echo ""
echo "✅ Проверка статусов:"
launchctl list | grep ragsearchbot

echo ""
echo "🎉 Готово! Бот будет запускаться автоматически."
echo ""
echo "📋 Полезные команды:"
echo "   • Остановить бот:     launchctl unload $LAUNCHD_DIR/com.ragsearchbot.bot.plist"
echo "   • Запустить бот:      launchctl load $LAUNCHD_DIR/com.ragsearchbot.bot.plist"
echo "   • Проверить статус:   launchctl list | grep ragsearchbot"
echo "   • Посмотреть логи:    tail -f $PROJECT_DIR/logs/bot_stdout.log"
