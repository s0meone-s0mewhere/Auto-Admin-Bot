FROM node:22.14-slim

WORKDIR /app

# Копируем package.json и package-lock.json из поддиректории
COPY auto_admin_bot_frontend/package*.json ./

# Устанавливаем зависимости
RUN npm install

# Копируем остальные файлы приложения
COPY auto_admin_bot_frontend/ ./

# Указываем порт и команду запуска
EXPOSE 3000
CMD ["npm", "start"]