# Media Team Discord Bot

Модульный Discord-бот на Python 3.11+, discord.py 2.x, SQLite и APScheduler.

## Что нужно заполнить вручную

В проекте **не нужны отдельные файлы с настройками для каждой функции**. Все настройки собраны в одном файле `.env`:

- `DISCORD_TOKEN` — единственное значение, которое обязательно нужно вставить вручную.
- ID серверов, каналов, категорий и ролей уже внесены в `.env.example` по предоставленному ТЗ. Перед запуском проверь, что они совпадают с Discord.
- Остальные параметры расписания, базы и логов имеют рабочие значения по умолчанию.

Файл `.env` создаётся автоматически при запуске `install.bat` (Windows) или `start.bat`, если его ещё нет. Сам токен бот создать или узнать не может: его нужно скопировать из Discord Developer Portal.

## Установка на Windows

1. Установи Python 3.11 или новее с сайта python.org, включив `Add Python to PATH`.
2. Запусти `install.bat`.
3. Открой `.env` и вставь токен вместо `PUT_YOUR_BOT_TOKEN_HERE`.
4. В Discord Developer Portal включи **Server Members Intent**.
5. Пригласи бота на оба сервера со scopes `bot` и `applications.commands` и правами из раздела ниже.
6. Запусти `start.bat`.

## Установка вручную

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Windows: copy .env.example .env
# Заполни DISCORD_TOKEN в .env
python main.py
```

## База данных

SQLite создаётся автоматически при первом запуске. Каталог для файла также создаётся автоматически. По умолчанию путь: `data/media_team.sqlite3`. Дополнительно включены WAL и busy timeout. Не создавай таблицы вручную и не перемещай файл БД во время работы бота.

Проверка базы без подключения к Discord:

```bash
python tests_database.py
```

## Требования Discord

- Включить **Server Members Intent** в Developer Portal.
- OAuth2 scopes: `bot`, `applications.commands`.
- Основной сервер: View Channels, Send Messages, Embed Links, Read Message History, Manage Channels, Manage Roles, Use Application Commands.
- Второй сервер: View Channels, Manage Roles, Server Members Intent.
- Роль бота должна находиться выше ролей Media Team, платформ и роли синхронизации.

## Матрица доступа ролей

| Роль | Приватные заявки | Одобрение/отказ | Выговоры |
|---|---|---|---|
| PR Manager | Просмотр и ответы | Да | Да |
| Deputy PR Manager | Просмотр и ответы | Да | Да |
| PR Assistant | Просмотр и ответы | Нет | Да |
| Media 1 / 2 / 3 | Только собственный канал заявки | Нет | Нет |
| Twitch / YouTube / TikTok | По умолчанию доступа к заявкам нет | Нет | Нет |

Автор заявки видит только собственный приватный канал. Бот имеет явный доступ к созданному каналу, несмотря на запрет для @everyone. PR Assistant включён в права приватного канала, но проверка на кнопках рассмотрения оставляет решение только PR Manager и Deputy PR Manager.

## Обязательные права и иерархия бота

- Основной сервер: View Channels, Send Messages, Embed Links, Read Message History, Manage Channels и Manage Roles.
- Второй сервер: View Channels и Manage Roles.
- В Discord Developer Portal включить Server Members Intent.
- Поднять роль бота выше Media 1, Twitch, YouTube, TikTok и роли синхронизации на втором сервере.
- Проверка при запуске выводит в `logs/bot.log` отсутствующие роли/каналы, недостающие разрешения и ошибки иерархии.

## Функции проекта

- Панели заявок Media Team, промокодов, помощи и зарплаты.
- Формы Discord Modals, приватные каналы заявок и последовательная нумерация.
- Рассмотрение заявок руководством, отклонение с причиной и архивирование.
- Восстановление persistent views после перезапуска.
- Еженедельные задания по часовому поясу Europe/Moscow.
- Регламент, информация о зарплате, выговоры и история выговоров.
- Синхронизация роли Media Team со второго сервера.
- SQLite-хранение данных и логирование.

## Переменные окружения

Все параметры и ID перечислены в `.env.example`. `DATABASE_PATH` и `LOG_PATH` могут быть относительными путями от папки проекта или абсолютными путями. Не публикуй `.env`: в нём находится секретный токен.

## Важное

Проверка `tests_database.py` тестирует создание файла SQLite, создание таблиц, счётчики заявок, защиту от повторного рассмотрения, лимит выговоров и регистр промокодов. Для реального запуска дополнительно требуется проверить права/ID Discord-серверов и выполнить тестовые заявки на отдельном тестовом сервере. Автоматический тест не может подтвердить доступность твоих каналов или корректность Discord-токена.
