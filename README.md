# Блогикум · Спринт 4

Локальный учебный проект на Python 3.12 и Django 5.1.1.

## Запуск в Git Bash на Windows

Из корня репозитория выполните команды по очереди.

```bash
python -m venv venv
source venv/Scripts/activate
python -m pip install -r requirements.txt
python blogicum/manage.py migrate
python blogicum/manage.py loaddata db.json
python -m pytest
python blogicum/manage.py runserver
```

Демонстрационные записи из db.json загружайте один раз на пустую базу.
Откройте http://127.0.0.1:8000/ и зарегистрируйтесь. Для входа в админку создайте администратора командой `python blogicum/manage.py createsuperuser`.

Для остановки сервера нажмите Ctrl+C. Письма сохраняются в blogicum/sent_emails, изображения пользователей в blogicum/media. Исходные ресурсы сайта хранятся в blogicum/assets. Конфигурация предназначена для локальной разработки с DEBUG=True и учебным ключом.
