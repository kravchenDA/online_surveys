# 📋 Online Surveys API

Дипломный проект — REST API для создания и прохождения онлайн-опросов.  
Реализован на **Django REST Framework** с использованием **PostgreSQL**, **Docker** и **Nginx**.

## 🎯 Возможности

- ✅ Создание, редактирование и удаление опросов (только для администратора)
- ✅ Добавление вопросов трёх типов:
  - Single Choice (один вариант)
  - Multiple Choice (несколько вариантов)
  - Text Answer (свободный текст)
- ✅ Прохождение опросов авторизованными пользователями
- ✅ Получение статистики по ответам (количество, проценты)
- ✅ Фильтрация и сортировка опросов
- ✅ Token-аутентификация
- ✅ Разграничение прав доступа (Admin / User)

## 🛠 Технологический стек

| Технология | Назначение |
|:---|:---|
| Python 3.12 | Язык программирования |
| Django 6.0 | Backend-фреймворк |
| Django REST Framework | Построение API |
| PostgreSQL 16 | База данных |
| Docker + Docker Compose | Контейнеризация |
| Nginx | Reverse proxy |
| psycopg2 | Драйвер PostgreSQL |

## 🚀 Быстрый старт

### 1. Клонировать репозиторий
```bash
git clone https://github.com/твой_username/online_surveys.git
cd online_surveys
```

### 2. Запустить через Docker (рекомендуется)
```bash
docker-compose up --build
```

После запуска проект доступен по адресам:
- **API:** http://localhost/api/
- **Admin-панель:** http://localhost/admin/
- **Browsable API (DRF):** http://localhost/api/surveys/

### 3. Локальный запуск (без Docker)
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## 👤 Создание администратора

```bash
docker-compose exec web python manage.py createsuperuser
```

## 🔐 Аутентификация

API использует **Token Authentication**.

### Регистрация
```http
POST /api/register/
{
  "username": "newuser",
  "password": "strongpassword123",
  "password2": "strongpassword123",
  "email": "user@example.com"
}
```

### Получение токена
```http
POST /api/login/
{
  "username": "newuser",
  "password": "strongpassword123"
}
```

### Использование токена
Во все защищённые запросы добавляй заголовок:
```
Authorization: Token <твой_токен>
```

## 📚 API Endpoints

### Опросы (Surveys)
| Метод | URL | Описание | Доступ |
|:---|:---|:---|:---|
| GET | `/api/surveys/` | Список всех опросов | Все |
| POST | `/api/surveys/` | Создать опрос | Admin |
| GET | `/api/surveys/{id}/` | Получить опрос | Все |
| PATCH | `/api/surveys/{id}/` | Обновить опрос | Admin |
| DELETE | `/api/surveys/{id}/` | Удалить опрос | Admin |
| GET | `/api/surveys/{id}/answers/` | Все ответы на опрос | Все |
| GET | `/api/surveys/{id}/answers_by_question/?question_id=X` | Ответы на конкретный вопрос | Все |
| GET | `/api/surveys/{id}/statistics/` | Статистика опроса | Все |

### Вопросы (Questions)
| Метод | URL | Описание | Доступ |
|:---|:---|:---|:---|
| GET | `/api/questions/` | Список вопросов | Все |
| POST | `/api/questions/` | Создать вопрос | Admin |
| GET | `/api/questions/?survey_id=X` | Вопросы конкретного опроса | Все |

### Варианты ответов (Answer Options)
| Метод | URL | Описание | Доступ |
|:---|:---|:---|:---|
| GET | `/api/answer-options/` | Список вариантов | Все |
| POST | `/api/answer-options/` | Создать вариант | Admin |

### Ответы пользователей (User Responses)
| Метод | URL | Описание | Доступ |
|:---|:---|:---|:---|
| GET | `/api/responses/` | Список ответов | Auth |
| POST | `/api/responses/` | Ответить на вопрос | Auth |

### Пользователи (Users)
| Метод | URL | Описание | Доступ |
|:---|:---|:---|:---|
| POST | `/api/register/` | Регистрация | Публичный |
| POST | `/api/login/` | Вход | Публичный |
| POST | `/api/logout/` | Выход | Auth |
| POST | `/api/change-password/` | Смена пароля | Auth |
| POST | `/api/reset-password/` | Сброс пароля | Admin |
| GET | `/api/users/` | Список пользователей | Auth |
| GET/PATCH/DELETE | `/api/users/{id}/` | Профиль пользователя | Auth (свой) / Admin (любой) |

### 🔍 Фильтрация и сортировка

**Фильтрация опросов:**
```
GET /api/surveys/?question_type=single
GET /api/surveys/?question_text=python
```

**Сортировка опросов:**
```
GET /api/surveys/?ordering=start_date
GET /api/surveys/?ordering=-end_date
```

## 🧪 Тестирование

Запуск всех тестов:
```bash
docker-compose exec web python manage.py test surveys
```

Покрытие:
- Unit-тесты моделей
- Integration-тесты API (CRUD, аутентификация, права доступа, статистика)

## 📁 Структура проекта

```
online_surveys/
├── config/              # Настройки проекта
│   ├── settings.py
│   └── urls.py
├── surveys/             # Основное приложение
│   ├── models.py        # Модели данных
│   ├── serializers.py   # DRF-сериализаторы
│   ├── views.py         # ViewSet'ы и API-логика
│   ├── permissions.py   # Кастомные права доступа
│   ├── tests.py         # Unit и Integration тесты
│   └── urls.py
├── Dockerfile
├── docker-compose.yml
├── nginx.conf
├── requirements.txt
└── README.md
```

## 👩‍💻 Автор

**Дарья Бубникович**  
Учитель информатики, выпускник курса Python-разработки.

📧 kravcenad@gmail.com