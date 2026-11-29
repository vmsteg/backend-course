# Лабораторная работа №3: Маршрутизация, параметры пути и query-параметры

**Студент:** Осипенко Юлия Юрьевна 
**Группа:** ПИЖ-б-о-25-1  
**Вариант:** 5 (базовый уровень)  
**Сущность:** Фильмы (movies)  
**Технология:** Python + Flask

## Содержание

1. Цель работы
2. Теоретическое обоснование
3. Выполнение практического примера
4. Выполнение индивидуального задания
5. Контрольные вопросы
6. Вывод
7. Список использованных источников

## Цель работы

Освоить различные способы передачи данных через URL. Научиться строить гибкие маршруты с параметрами пути и query-параметрами, комбинировать их, обрабатывать вложенные ресурсы и валидировать входные данные. Понять разницу между `req.params`, `req.query` и `req.body`.

## Теоретическое обоснование

**Маршрутизация (routing)** — это механизм сопоставления HTTP-запроса (метод + URL) с кодом-обработчиком на сервере. Каждый маршрут определяет, какой код выполнится при обращении клиента по конкретному адресу. В Express маршрут описывается как `app.METHOD(PATH, HANDLER)`, где METHOD — HTTP-метод (get, post, put, delete, patch), PATH — путь URL (может содержать параметры), HANDLER — функция-обработчик, принимающая `req` и `res`. Во Flask маршрут задаётся декоратором `@app.route()`.

При обработке запроса сервер может получать данные из трёх мест:

| Источник | Где находится | Express | Flask |
|----------|---------------|---------|-------|
| Параметры пути | Часть URL: `/movies/42` | `req.params.id` | `<int:movie_id>` |
| Query-параметры | После `?`: `/movies?year=2014` | `req.query.year` | `request.args.get('year')` |
| Тело запроса | Тело POST/PUT/PATCH | `req.body` | `request.json` |

**Параметры пути** — это именованная часть URL, которая извлекается сервером и передаётся в обработчик. Пример: `GET /movies/42`, где параметр `id = 42`. В Express параметр всегда строка (нужен `parseInt`), во Flask можно указать тип: `<int:movie_id>`, `<string:genre>`. Параметров может быть несколько, они могут быть вложенными.

**Query-параметры** — это пары «ключ=значение», передаваемые после `?` в URL. Они используются для фильтрации, сортировки, пагинации, поиска. Всегда строки (нужно приводить типы), могут быть множественные значения (`?tag=js&tag=node`), отсутствующий параметр — `undefined` в Express, `None` во Flask.

**Вложенные маршруты (nested routes)** отражают иерархию ресурсов: один ресурс принадлежит другому. Например: `GET /genres/:genre/movies` — все фильмы жанра, `GET /movies/:id/actors` — актёры фильма.

**Валидация параметров** — параметры приходят как строки, поэтому нужна проверка типов, диапазонов и белых списков. При невалидных данных возвращается `400 Bad Request`, при отсутствии ресурса — `404 Not Found`. Правило: более специфичные маршруты должны идти раньше более общих — Express проверяет маршруты в порядке объявления.

## Выполнение практического примера

### Шаг 1. Подготовка проекта

```bash
mkdir lab3-routing-params
cd lab3-routing-params
python -m venv venv
source venv/bin/activate      # Linux/Mac
# venv\Scripts\activate       # Windows
pip install flask
```

### Шаг 2. Создание сервера (app.py) — базовый пример

```python
from flask import Flask, jsonify, request
import time

app = Flask(__name__)

cities = [
    {"id": 1, "name": "Москва", "population": 13000000, "country": "Россия", "area": 2561},
    {"id": 2, "name": "Санкт-Петербург", "population": 5600000, "country": "Россия", "area": 1439},
    {"id": 3, "name": "Новосибирск", "population": 1600000, "country": "Россия", "area": 505},
    {"id": 4, "name": "Екатеринбург", "population": 1500000, "country": "Россия", "area": 1112},
    {"id": 5, "name": "Казань", "population": 1250000, "country": "Россия", "area": 425}
]

@app.before_request
def log_request():
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {request.method} {request.path}")

# ========== БАЗОВЫЙ УРОВЕНЬ ==========

@app.route('/cities')
def get_cities():
    return jsonify({"count": len(cities), "cities": cities})

@app.route('/cities/<int:city_id>')
def get_city(city_id):
    city = next((c for c in cities if c["id"] == city_id), None)
    if not city:
        return jsonify({"error": "Город не найден"}), 404
    return jsonify(city)

@app.route('/cities/<int:city_id>/area')
def get_city_area(city_id):
    city = next((c for c in cities if c["id"] == city_id), None)
    if not city:
        return jsonify({"error": "Город не найден"}), 404
    return jsonify({"city": city["name"], "area": city["area"], "unit": "км²"})

@app.route('/countries/<string:country>/cities')
def get_country_cities(country):
    filtered = [c for c in cities if c["country"].lower() == country.lower()]
    return jsonify({"country": country, "count": len(filtered), "cities": filtered})

# ========== СРЕДНИЙ УРОВЕНЬ ==========

@app.route('/cities/search')
def search_cities():
    result = list(cities)

    search = request.args.get('search')
    if search:
        result = [c for c in result if search.lower() in c["name"].lower()]

    country = request.args.get('country')
    if country:
        result = [c for c in result if c["country"].lower() == country.lower()]

    sort = request.args.get('sort')
    order = request.args.get('order', 'asc')

    if sort:
        allowed = ['id', 'name', 'population', 'area']
        if sort not in allowed:
            return jsonify({"error": f"sort должен быть одним из: {allowed}"}), 400
        if order not in ['asc', 'desc']:
            return jsonify({"error": "order должен быть asc или desc"}), 400
        result.sort(key=lambda x: x[sort], reverse=(order == 'desc'))

    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)

    if page < 1:
        return jsonify({"error": "page должен быть >= 1"}), 400
    if limit < 1 or limit > 100:
        return jsonify({"error": "limit должен быть от 1 до 100"}), 400

    start = (page - 1) * limit
    paginated = result[start:start + limit]

    return jsonify({
        "count": len(result),
        "page": page,
        "limit": limit,
        "totalPages": (len(result) + limit - 1) // limit,
        "cities": paginated
    })

# ========== ПРОДВИНУТЫЙ УРОВЕНЬ ==========

@app.route('/cities/<int:city_id>/details')
def get_city_details(city_id):
    city = next((c for c in cities if c["id"] == city_id), None)
    if not city:
        return jsonify({"error": "Город не найден"}), 404
    districts = [
        {"id": 1, "name": "Центральный", "cityId": city_id},
        {"id": 2, "name": "Северный", "cityId": city_id}
    ]
    return jsonify({"city": city, "districts": districts, "attractions": ["Кремль", "Парк", "Музей"]})

@app.route('/countries/<string:country>/cities/<int:city_id>')
def get_country_city(country, city_id):
    city = next((c for c in cities
                 if c["id"] == city_id and c["country"].lower() == country.lower()), None)
    if not city:
        return jsonify({"error": f"Город с ID={city_id} не найден в стране {country}"}), 404
    return jsonify({"country": country, "city": city})

# ========== ОБРАБОТКА 404 ==========

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Маршрут не найден"}), 404

if __name__ == '__main__':
    app.run(port=3000, debug=True)
```

### Шаг 3. Запуск сервера

```bash
python app.py
```

### Шаг 4. Проверка работы базового примера

| № | Запрос | Ожидаемый результат |
|---|--------|---------------------|
| 1 | `GET http://localhost:3000/cities` | Все города |
| 2 | `GET http://localhost:3000/cities/1` | Москва |
| 3 | `GET http://localhost:3000/cities/999` | 404 Not Found |
| 4 | `GET http://localhost:3000/cities/abc` | 404 Not Found (несовпадение маршрута) |
| 5 | `GET http://localhost:3000/cities/1/area` | Площадь Москвы |
| 6 | `GET http://localhost:3000/countries/Россия/cities` | Города России |
| 7 | `GET http://localhost:3000/cities/search?search=Москва` | Поиск |
| 8 | `GET http://localhost:3000/cities/search?sort=population&order=desc` | Сортировка |
| 9 | `GET http://localhost:3000/cities/search?page=1&limit=2` | Пагинация |
| 10 | `GET http://localhost:3000/cities/1/details` | Детали с вложенными |
| 11 | `GET http://localhost:3000/countries/Россия/cities/1` | Город в стране |
| 12 | `GET http://localhost:3000/anything-else` | 404 |

## Выполнение индивидуального задания

**Вариант 5 (базовый уровень). Сущность: Фильмы (movies).**

Поля: `id`, `title`, `year`, `genre`, `actors`.

### Требования базового уровня

1. 4 эндпоинта с параметрами пути:
   - `GET /movies` — все фильмы;
   - `GET /movies/:id` — один фильм;
   - `GET /movies/:id/actors` — вложенный ресурс (актёры фильма);
   - `GET /genres/:genre/movies` — фильмы жанра (категория).
2. Обработка `400 Bad Request` при нечисловом `id`.
3. Обработка `404 Not Found` при отсутствии элемента.
4. Настроен автоматический перезапуск (`debug=True`).

### Структура проекта

```text
lab3-movies/
├── app.py
├── requirements.txt
├── README.md
└── screen/
```

### Код сервера (app.py)

```python
from flask import Flask, jsonify

app = Flask(__name__)

# ============ ХРАНИЛИЩЕ ДАННЫХ ============
movies = [
    {
        "id": 1,
        "title": "Интерстеллар",
        "year": 2014,
        "genre": "Фантастика",
        "actors": ["Мэттью Макконахи", "Энн Хэтэуэй"]
    },
    {
        "id": 2,
        "title": "Начало",
        "year": 2010,
        "genre": "Фантастика",
        "actors": ["Леонардо ДиКаприо", "Джозеф Гордон-Левитт"]
    },
    {
        "id": 3,
        "title": "Зеленая миля",
        "year": 1999,
        "genre": "Драма",
        "actors": ["Том Хэнкс", "Майкл Кларк Дункан"]
    },
    {
        "id": 4,
        "title": "Титаник",
        "year": 1997,
        "genre": "Мелодрама",
        "actors": ["Леонардо ДиКаприо", "Кейт Уинслет"]
    }
]

# ============ 1. ПОЛУЧЕНИЕ ВСЕХ ФИЛЬМОВ ============
@app.route("/movies", methods=["GET"])
def get_movies():
    result = []
    for movie in movies:
        result.append({
            "id": movie["id"],
            "title": movie["title"],
            "year": movie["year"]
        })
    return jsonify(result)

# ============ 2. ПОЛУЧЕНИЕ ФИЛЬМА ПО ID ============
@app.route("/movies/<movie_id>", methods=["GET"])
def get_movie(movie_id):
    # Проверка, является ли ID числом
    if not movie_id.isdigit():
        return jsonify({
            "error": "ID фильма должен быть числом"
        }), 400

    movie_id = int(movie_id)

    for movie in movies:
        if movie["id"] == movie_id:
            return jsonify(movie)

    return jsonify({
        "error": "Фильм не найден"
    }), 404

# ============ 3. ПОЛУЧЕНИЕ АКТЕРОВ ФИЛЬМА (ВЛОЖЕННЫЙ РЕСУРС) ============
@app.route("/movies/<movie_id>/actors", methods=["GET"])
def get_movie_actors(movie_id):
    if not movie_id.isdigit():
        return jsonify({
            "error": "ID фильма должен быть числом"
        }), 400

    movie_id = int(movie_id)

    for movie in movies:
        if movie["id"] == movie_id:
            return jsonify({
                "movie": movie["title"],
                "actors": movie["actors"]
            })

    return jsonify({
        "error": "Фильм не найден"
    }), 404

# ============ 4. ПОЛУЧЕНИЕ ФИЛЬМОВ ПО ЖАНРУ (КАТЕГОРИЯ) ============
@app.route("/genres/<genre>/movies", methods=["GET"])
def get_movies_by_genre(genre):
    result = []
    for movie in movies:
        if movie["genre"].lower() == genre.lower():
            result.append({
                "id": movie["id"],
                "title": movie["title"],
                "year": movie["year"]
            })
    return jsonify({
        "genre": genre,
        "count": len(result),
        "movies": result
    })

# ============ ОБРАБОТКА 404 ============
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Маршрут не найден"
    }), 404

# ============ ЗАПУСК СЕРВЕРА ============
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=3000,
        debug=True
    )
```

### Запуск сервера

```bash
python app.py
```

Сервер запустится на `http://127.0.0.1:3000`. Флаг `debug=True` обеспечивает автоматический перезапуск при изменении кода.

### Проверка индивидуального задания в браузере

| № | URL | Ожидаемый результат |
|---|-----|---------------------|
| 1 | `http://127.0.0.1:3000/movies` | Все 4 фильма (id, title, year) |
| 2 | `http://127.0.0.1:3000/movies/1` | Фильм «Интерстеллар» (полная информация) |
| 3 | `http://127.0.0.1:3000/movies/999` | 404: Фильм не найден |
| 4 | `http://127.0.0.1:3000/movies/abc` | 400: ID фильма должен быть числом |
| 5 | `http://127.0.0.1:3000/movies/1/actors` | Актёры фильма «Интерстеллар» |
| 6 | `http://127.0.0.1:3000/movies/abc/actors` | 400: ID фильма должен быть числом |
| 7 | `http://127.0.0.1:3000/genres/Фантастика/movies` | 2 фильма жанра Фантастика |
| 8 | `http://127.0.0.1:3000/genres/Драма/movies` | 1 фильм жанра Драма |
| 9 | `http://127.0.0.1:3000/genres/Комедия/movies` | Пустой список (count: 0) |
| 10 | `http://127.0.0.1:3000/anything-else` | 404: Маршрут не найден |

### Примеры ответов сервера

**GET All Movies — GET /movies**

![Все фильмы](screen/01_movies_all.PNG)

**GET Movie by ID — GET /movies/1**

![Фильм по ID](screen/02_movies_by_id.PNG)

**GET Movie Actors — GET /movies/1/actors**

![Актёры фильма](screen/03_movies_actors.PNG)

**GET Movies by Genre — GET /genres/Фантастика/movies**

![Фильмы по жанру](screen/04_movies_by_genre.PNG)

**Ошибка 404 — GET /movies/999**

![404 фильм](screen/05_404_movie.PNG)

**Ошибка 400 (ID не число) — GET /movies/abc**

![400 ID](screen/06_400_id.PNG)

**Ошибка 404 (маршрут не найден) — GET /anything-else**

![404 маршрут](screen/07_404_route.PNG)

## Контрольные вопросы

**1. Как получить параметры пути во Flask? Чем они отличаются от query-параметров?**

Параметры пути задаются в декораторе `@app.route("/movies/<movie_id>")` и передаются в функцию-обработчик как аргументы. Во Flask можно указать тип: `<int:movie_id>`, `<string:genre>`, `<float:price>`.

```python
@app.route("/movies/<int:movie_id>")
def get_movie(movie_id):
    ...
```

Query-параметры получаются через `request.args.get('name')`:

```python
search = request.args.get('search')
page = request.args.get('page', 1, type=int)
```

**Отличие:** параметры пути — часть URL до `?`, идентифицируют ресурс. Query-параметры — после `?`, используются для фильтрации, сортировки, пагинации.

**2. Как задать значение по умолчанию для query-параметра во Flask?**

```python
page = request.args.get('page', 1, type=int)
limit = request.args.get('limit', 10, type=int)
```

Второй аргумент — значение по умолчанию, `type=int` — автоматическое приведение типа.

**3. Как обработать нечисловой ID в параметре пути?**

Если маршрут объявлен как `<movie_id>` (без типа), параметр приходит строкой. Проверяем через `isdigit()`:

```python
if not movie_id.isdigit():
    return jsonify({"error": "ID фильма должен быть числом"}), 400
```

Если маршрут объявлен как `<int:movie_id>`, Flask сам вернёт 404 при нечисловом значении, поэтому для обработки 400 используется строковый параметр с ручной проверкой.

**4. Как вернуть 404 при отсутствии ресурса?**

```python
for movie in movies:
    if movie["id"] == movie_id:
        return jsonify(movie)
return jsonify({"error": "Фильм не найден"}), 404
```

**5. Как реализовать вложенный ресурс (актёры фильма)?**

```python
@app.route("/movies/<movie_id>/actors")
def get_movie_actors(movie_id):
    if not movie_id.isdigit():
        return jsonify({"error": "ID фильма должен быть числом"}), 400
    movie_id = int(movie_id)
    for movie in movies:
        if movie["id"] == movie_id:
            return jsonify({"movie": movie["title"], "actors": movie["actors"]})
    return jsonify({"error": "Фильм не найден"}), 404
```

**6. Как реализовать фильтрацию по категории (жанру)?**

```python
@app.route("/genres/<genre>/movies")
def get_movies_by_genre(genre):
    result = [m for m in movies if m["genre"].lower() == genre.lower()]
    return jsonify({"genre": genre, "count": len(result), "movies": result})
```

Регистронезависимое сравнение через `.lower()`.

**7. Как обработать 404 для несуществующего маршрута?**

```python
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Маршрут не найден"}), 404
```

**8. Как настроить автоматический перезапуск сервера?**

```python
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=3000, debug=True)
```

Флаг `debug=True` включает режим отладки и автоматический перезапуск при изменении кода.

**9. Почему важен порядок объявления маршрутов?**

Flask сопоставляет запрос с первым подходящим маршрутом. Более специфичные маршруты (`/movies/<id>/actors`) должны идти раньше общих (`/movies/<id>`), иначе общий маршрут перехватит запрос. В данном примере порядок корректен: `/movies` → `/movies/<movie_id>` → `/movies/<movie_id>/actors` → `/genres/<genre>/movies`.

## Вывод

В ходе лабораторной работы я освоила различные способы передачи данных через URL: параметры пути, query-параметры и их комбинации. Научилась строить гибкие маршруты во Flask, обрабатывать вложенные ресурсы и валидировать входные данные.

Для индивидуального задания (вариант 5, сущность «Фильмы») реализован REST-подобный API с полями `id`, `title`, `year`, `genre`, `actors`. Реализованы:

- 4 эндпоинта с параметрами пути: `/movies`, `/movies/<movie_id>`, `/movies/<movie_id>/actors`, `/genres/<genre>/movies`;
- обработка `400 Bad Request` при нечисловом `id`;
- обработка `404 Not Found` при отсутствии фильма и для несуществующих маршрутов;
- автоматический перезапуск сервера (`debug=True`).

Основная трудность — обработка нечислового ID: во Flask при объявлении `<int:movie_id>` нечисловое значение автоматически приводит к 404, поэтому для явного возврата 400 используется строковый параметр `<movie_id>` с ручной проверкой через `isdigit()`. Также важно соблюдать порядок объявления маршрутов: вложенный ресурс `/movies/<movie_id>/actors` объявлен после `/movies/<movie_id>`, но благодаря разной длине пути конфликтов не возникает.

Проверка выполнялась в браузере (все эндпоинты — GET). Все 4 эндпоинта работают корректно, возвращают ожидаемые коды ответов: 200 при успехе, 400 при невалидном ID, 404 при отсутствии ресурса или маршрута.

## Список использованных источников

1. Flask – Routing – https://flask.palletsprojects.com/en/latest/quickstart/#routing
2. Flask – Request – https://flask.palletsprojects.com/en/latest/api/#incoming-request-data
3. Flask – Error Handlers – https://flask.palletsprojects.com/en/latest/errorhandling/
4. Express – Routing – https://expressjs.com/en/guide/routing.html
5. HTTP-методы (MDN) – https://developer.mozilla.org/ru/docs/Web/HTTP/Methods
6. URL-параметры (MDN) – https://developer.mozilla.org/ru/docs/Learn/Common_questions/What_is_a_URL
7. REST API Tutorial – https://restfulapi.net/
8. Postman Learning Center – https://learning.postman.com/
9. Методические указания к лабораторной работе №3.# Лабораторная работа №3: Маршрутизация, параметры пути и query-параметры

**Студент:** Алейникова Юлия Андреевна  
**Группа:** ПИЖ-б-о-25-1  
**Вариант:** 5 (базовый уровень)  
**Сущность:** Фильмы (movies)  
**Технология:** Python + Flask

## Содержание

1. Цель работы
2. Теоретическое обоснование
3. Выполнение практического примера
4. Выполнение индивидуального задания
5. Контрольные вопросы
6. Вывод
7. Список использованных источников

## Цель работы

Освоить различные способы передачи данных через URL. Научиться строить гибкие маршруты с параметрами пути и query-параметрами, комбинировать их, обрабатывать вложенные ресурсы и валидировать входные данные. Понять разницу между `req.params`, `req.query` и `req.body`.

## Теоретическое обоснование

**Маршрутизация (routing)** — это механизм сопоставления HTTP-запроса (метод + URL) с кодом-обработчиком на сервере. Каждый маршрут определяет, какой код выполнится при обращении клиента по конкретному адресу. В Express маршрут описывается как `app.METHOD(PATH, HANDLER)`, где METHOD — HTTP-метод (get, post, put, delete, patch), PATH — путь URL (может содержать параметры), HANDLER — функция-обработчик, принимающая `req` и `res`. Во Flask маршрут задаётся декоратором `@app.route()`.

При обработке запроса сервер может получать данные из трёх мест:

| Источник | Где находится | Express | Flask |
|----------|---------------|---------|-------|
| Параметры пути | Часть URL: `/movies/42` | `req.params.id` | `<int:movie_id>` |
| Query-параметры | После `?`: `/movies?year=2014` | `req.query.year` | `request.args.get('year')` |
| Тело запроса | Тело POST/PUT/PATCH | `req.body` | `request.json` |

**Параметры пути** — это именованная часть URL, которая извлекается сервером и передаётся в обработчик. Пример: `GET /movies/42`, где параметр `id = 42`. В Express параметр всегда строка (нужен `parseInt`), во Flask можно указать тип: `<int:movie_id>`, `<string:genre>`. Параметров может быть несколько, они могут быть вложенными.

**Query-параметры** — это пары «ключ=значение», передаваемые после `?` в URL. Они используются для фильтрации, сортировки, пагинации, поиска. Всегда строки (нужно приводить типы), могут быть множественные значения (`?tag=js&tag=node`), отсутствующий параметр — `undefined` в Express, `None` во Flask.

**Вложенные маршруты (nested routes)** отражают иерархию ресурсов: один ресурс принадлежит другому. Например: `GET /genres/:genre/movies` — все фильмы жанра, `GET /movies/:id/actors` — актёры фильма.

**Валидация параметров** — параметры приходят как строки, поэтому нужна проверка типов, диапазонов и белых списков. При невалидных данных возвращается `400 Bad Request`, при отсутствии ресурса — `404 Not Found`. Правило: более специфичные маршруты должны идти раньше более общих — Express проверяет маршруты в порядке объявления.

## Выполнение практического примера

### Шаг 1. Подготовка проекта

```bash
mkdir lab3-routing-params
cd lab3
python -m venv venv
pip install flask
```

### Шаг 2. Создание сервера (app.py) — базовый пример

```python
from flask import Flask, jsonify, request
import time

app = Flask(__name__)

cities = [
    {"id": 1, "name": "Москва", "population": 13000000, "country": "Россия", "area": 2561},
    {"id": 2, "name": "Санкт-Петербург", "population": 5600000, "country": "Россия", "area": 1439},
    {"id": 3, "name": "Новосибирск", "population": 1600000, "country": "Россия", "area": 505},
    {"id": 4, "name": "Екатеринбург", "population": 1500000, "country": "Россия", "area": 1112},
    {"id": 5, "name": "Казань", "population": 1250000, "country": "Россия", "area": 425}
]

@app.before_request
def log_request():
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {request.method} {request.path}")

# ========== БАЗОВЫЙ УРОВЕНЬ ==========

@app.route('/cities')
def get_cities():
    return jsonify({"count": len(cities), "cities": cities})

@app.route('/cities/<int:city_id>')
def get_city(city_id):
    city = next((c for c in cities if c["id"] == city_id), None)
    if not city:
        return jsonify({"error": "Город не найден"}), 404
    return jsonify(city)

@app.route('/cities/<int:city_id>/area')
def get_city_area(city_id):
    city = next((c for c in cities if c["id"] == city_id), None)
    if not city:
        return jsonify({"error": "Город не найден"}), 404
    return jsonify({"city": city["name"], "area": city["area"], "unit": "км²"})

@app.route('/countries/<string:country>/cities')
def get_country_cities(country):
    filtered = [c for c in cities if c["country"].lower() == country.lower()]
    return jsonify({"country": country, "count": len(filtered), "cities": filtered})

# ========== СРЕДНИЙ УРОВЕНЬ ==========

@app.route('/cities/search')
def search_cities():
    result = list(cities)

    search = request.args.get('search')
    if search:
        result = [c for c in result if search.lower() in c["name"].lower()]

    country = request.args.get('country')
    if country:
        result = [c for c in result if c["country"].lower() == country.lower()]

    sort = request.args.get('sort')
    order = request.args.get('order', 'asc')

    if sort:
        allowed = ['id', 'name', 'population', 'area']
        if sort not in allowed:
            return jsonify({"error": f"sort должен быть одним из: {allowed}"}), 400
        if order not in ['asc', 'desc']:
            return jsonify({"error": "order должен быть asc или desc"}), 400
        result.sort(key=lambda x: x[sort], reverse=(order == 'desc'))

    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)

    if page < 1:
        return jsonify({"error": "page должен быть >= 1"}), 400
    if limit < 1 or limit > 100:
        return jsonify({"error": "limit должен быть от 1 до 100"}), 400

    start = (page - 1) * limit
    paginated = result[start:start + limit]

    return jsonify({
        "count": len(result),
        "page": page,
        "limit": limit,
        "totalPages": (len(result) + limit - 1) // limit,
        "cities": paginated
    })

# ========== ПРОДВИНУТЫЙ УРОВЕНЬ ==========

@app.route('/cities/<int:city_id>/details')
def get_city_details(city_id):
    city = next((c for c in cities if c["id"] == city_id), None)
    if not city:
        return jsonify({"error": "Город не найден"}), 404
    districts = [
        {"id": 1, "name": "Центральный", "cityId": city_id},
        {"id": 2, "name": "Северный", "cityId": city_id}
    ]
    return jsonify({"city": city, "districts": districts, "attractions": ["Кремль", "Парк", "Музей"]})

@app.route('/countries/<string:country>/cities/<int:city_id>')
def get_country_city(country, city_id):
    city = next((c for c in cities
                 if c["id"] == city_id and c["country"].lower() == country.lower()), None)
    if not city:
        return jsonify({"error": f"Город с ID={city_id} не найден в стране {country}"}), 404
    return jsonify({"country": country, "city": city})

# ========== ОБРАБОТКА 404 ==========

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Маршрут не найден"}), 404

if __name__ == '__main__':
    app.run(port=3000, debug=True)
```

### Шаг 3. Запуск сервера

```bash
python app.py
```

### Шаг 4. Проверка работы базового примера

| № | Запрос | Ожидаемый результат |
|---|--------|---------------------|
| 1 | `GET http://localhost:3000/cities` | Все города |
| 2 | `GET http://localhost:3000/cities/1` | Москва |
| 3 | `GET http://localhost:3000/cities/999` | 404 Not Found |
| 4 | `GET http://localhost:3000/cities/abc` | 404 Not Found (несовпадение маршрута) |
| 5 | `GET http://localhost:3000/cities/1/area` | Площадь Москвы |
| 6 | `GET http://localhost:3000/countries/Россия/cities` | Города России |
| 7 | `GET http://localhost:3000/cities/search?search=Москва` | Поиск |
| 8 | `GET http://localhost:3000/cities/search?sort=population&order=desc` | Сортировка |
| 9 | `GET http://localhost:3000/cities/search?page=1&limit=2` | Пагинация |
| 10 | `GET http://localhost:3000/cities/1/details` | Детали с вложенными |
| 11 | `GET http://localhost:3000/countries/Россия/cities/1` | Город в стране |
| 12 | `GET http://localhost:3000/anything-else` | 404 |

## Выполнение индивидуального задания

**Вариант 5 (базовый уровень). Сущность: Фильмы (movies).**

Поля: `id`, `title`, `year`, `genre`, `actors`.

### Требования базового уровня

1. 4 эндпоинта с параметрами пути:
   - `GET /movies` — все фильмы;
   - `GET /movies/:id` — один фильм;
   - `GET /movies/:id/actors` — вложенный ресурс (актёры фильма);
   - `GET /genres/:genre/movies` — фильмы жанра (категория).
2. Обработка `400 Bad Request` при нечисловом `id`.
3. Обработка `404 Not Found` при отсутствии элемента.
4. Настроен автоматический перезапуск (`debug=True`).

### Структура проекта

```text
lab3/
├── app.py
├── README.md
└── screen/
```

### Код сервера (app.py)

```python
from flask import Flask, jsonify

app = Flask(__name__)

# ============ ХРАНИЛИЩЕ ДАННЫХ ============
movies = [
    {
        "id": 1,
        "title": "Интерстеллар",
        "year": 2014,
        "genre": "Фантастика",
        "actors": ["Мэттью Макконахи", "Энн Хэтэуэй"]
    },
    {
        "id": 2,
        "title": "Начало",
        "year": 2010,
        "genre": "Фантастика",
        "actors": ["Леонардо ДиКаприо", "Джозеф Гордон-Левитт"]
    },
    {
        "id": 3,
        "title": "Зеленая миля",
        "year": 1999,
        "genre": "Драма",
        "actors": ["Том Хэнкс", "Майкл Кларк Дункан"]
    },
    {
        "id": 4,
        "title": "Титаник",
        "year": 1997,
        "genre": "Мелодрама",
        "actors": ["Леонардо ДиКаприо", "Кейт Уинслет"]
    }
]

# ============ 1. ПОЛУЧЕНИЕ ВСЕХ ФИЛЬМОВ ============
@app.route("/movies", methods=["GET"])
def get_movies():
    result = []
    for movie in movies:
        result.append({
            "id": movie["id"],
            "title": movie["title"],
            "year": movie["year"]
        })
    return jsonify(result)

# ============ 2. ПОЛУЧЕНИЕ ФИЛЬМА ПО ID ============
@app.route("/movies/<movie_id>", methods=["GET"])
def get_movie(movie_id):
    # Проверка, является ли ID числом
    if not movie_id.isdigit():
        return jsonify({
            "error": "ID фильма должен быть числом"
        }), 400

    movie_id = int(movie_id)

    for movie in movies:
        if movie["id"] == movie_id:
            return jsonify(movie)

    return jsonify({
        "error": "Фильм не найден"
    }), 404

# ============ 3. ПОЛУЧЕНИЕ АКТЕРОВ ФИЛЬМА (ВЛОЖЕННЫЙ РЕСУРС) ============
@app.route("/movies/<movie_id>/actors", methods=["GET"])
def get_movie_actors(movie_id):
    if not movie_id.isdigit():
        return jsonify({
            "error": "ID фильма должен быть числом"
        }), 400

    movie_id = int(movie_id)

    for movie in movies:
        if movie["id"] == movie_id:
            return jsonify({
                "movie": movie["title"],
                "actors": movie["actors"]
            })

    return jsonify({
        "error": "Фильм не найден"
    }), 404

# ============ 4. ПОЛУЧЕНИЕ ФИЛЬМОВ ПО ЖАНРУ (КАТЕГОРИЯ) ============
@app.route("/genres/<genre>/movies", methods=["GET"])
def get_movies_by_genre(genre):
    result = []
    for movie in movies:
        if movie["genre"].lower() == genre.lower():
            result.append({
                "id": movie["id"],
                "title": movie["title"],
                "year": movie["year"]
            })
    return jsonify({
        "genre": genre,
        "count": len(result),
        "movies": result
    })

# ============ ОБРАБОТКА 404 ============
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Маршрут не найден"
    }), 404

# ============ ЗАПУСК СЕРВЕРА ============
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=3000,
        debug=True
    )
```

### Запуск сервера

```bash
python app.py
```

Сервер запустится на `http://127.0.0.1:3000`. Флаг `debug=True` обеспечивает автоматический перезапуск при изменении кода.

### Проверка индивидуального задания в браузере

| № | URL | Ожидаемый результат |
|---|-----|---------------------|
| 1 | `http://127.0.0.1:3000/movies` | Все 4 фильма (id, title, year) |
| 2 | `http://127.0.0.1:3000/movies/1` | Фильм «Интерстеллар» (полная информация) |
| 3 | `http://127.0.0.1:3000/movies/999` | 404: Фильм не найден |
| 4 | `http://127.0.0.1:3000/movies/abc` | 400: ID фильма должен быть числом |
| 5 | `http://127.0.0.1:3000/movies/1/actors` | Актёры фильма «Интерстеллар» |
| 6 | `http://127.0.0.1:3000/movies/abc/actors` | 400: ID фильма должен быть числом |
| 7 | `http://127.0.0.1:3000/genres/Фантастика/movies` | 2 фильма жанра Фантастика |
| 8 | `http://127.0.0.1:3000/genres/Драма/movies` | 1 фильм жанра Драма |
| 9 | `http://127.0.0.1:3000/genres/Комедия/movies` | Пустой список (count: 0) |
| 10 | `http://127.0.0.1:3000/anything-else` | 404: Маршрут не найден |

### Примеры ответов сервера

**GET All Movies — GET /movies**

![Все фильмы](screen/one.PNG)

**GET Movie by ID — GET /movies/1**

![Фильм по ID](screen/two.PNG)

**GET Movie Actors — GET /movies/1/actors**

![Актёры фильма](screen/three.PNG)

**GET Movies by Genre — GET /genres/Фантастика/movies**

![Фильмы по жанру](screen/four.PNG)

**Ошибка 404 — GET /movies/999**

![404 фильм](screen/six.PNG)

**Ошибка 400 (ID не число) — GET /movies/abc**

![400 ID](screen/five.PNG)

**Ошибка 404 (маршрут не найден) — GET /anything-else**

![404 маршрут](screen/seven.PNG)


# Проверка через Postman


Коллекция **Lab3 Movies** содержит 8 запросов:

| № | Запрос | Метод | URL |
|---|--------|-------|-----|
| 1 | Get All Movies | GET | `http://127.0.0.1:3000/movies` |
| 2 | Get Movie by ID | GET | `http://127.0.0.1:3000/movies/1` |
| 3 | Get Movie Actors | GET | `http://127.0.0.1:3000/movies/1/actors` |
| 4 | Get Movies by Genre | GET | `http://127.0.0.1:3000/genres/Фантастика/movies` |
| 5 | Get Movie 404 | GET | `http://127.0.0.1:3000/movies/999` |
| 6 | Get Movie Invalid ID (400) | GET | `http://127.0.0.1:3000/movies/abc` |
| 7 | Get Invalid Route (404) | GET | `http://127.0.0.1:3000/unknows` |
| 8 | Get Actors Invalid ID (400) | GET | `http://127.0.0.1:3000/movies/abc/actors` |


**Скриншот запроса Get All Movies:**

![GET все фильмы Postman](screen/eight.PNG)

**Скриншот запроса Get Movie by ID:**

![GET фильм по ID Postman](screen/nine.PNG)

**Скриншот запроса Get Movie Actors:**

![GET актёры Postman](screen/ten.PNG)

**Скриншот запроса Get Movies by Genre:**

![GET фильмы по жанру Postman](screen/eleven.PNG)


**Скриншот запроса Get Movie Invalid ID (400):**

![400 ID Postman](screen/twelve.PNG)


## Итог проверки через Postman

- Все 4 базовых эндпоинта (`/movies`, `/movies/:id`, `/movies/:id/actors`, `/genres/:genre/movies`) возвращают корректные данные.
- Обработка `400 Bad Request` работает при нечисловом ID как для основного ресурса, так и для вложенного.
- Обработка `404 Not Found` работает при отсутствии фильма и для несуществующих маршрутов.
- Автотесты подтверждают структуру JSON-ответов и ожидаемые коды состояния.
- Регистронезависимый поиск по жанру (`Фантастика` / `фантастика`) работает корректно.


## Контрольные вопросы

**1. Как получить параметры пути во Flask? Чем они отличаются от query-параметров?**

Параметры пути задаются в декораторе `@app.route("/movies/<movie_id>")` и передаются в функцию-обработчик как аргументы. Во Flask можно указать тип: `<int:movie_id>`, `<string:genre>`, `<float:price>`.

```python
@app.route("/movies/<int:movie_id>")
def get_movie(movie_id):
    ...
```

Query-параметры получаются через `request.args.get('name')`:

```python
search = request.args.get('search')
page = request.args.get('page', 1, type=int)
```

**Отличие:** параметры пути — часть URL до `?`, идентифицируют ресурс. Query-параметры — после `?`, используются для фильтрации, сортировки, пагинации.

**2. Как задать значение по умолчанию для query-параметра во Flask?**

```python
page = request.args.get('page', 1, type=int)
limit = request.args.get('limit', 10, type=int)
```

Второй аргумент — значение по умолчанию, `type=int` — автоматическое приведение типа.

**3. Как обработать нечисловой ID в параметре пути?**

Если маршрут объявлен как `<movie_id>` (без типа), параметр приходит строкой. Проверяем через `isdigit()`:

```python
if not movie_id.isdigit():
    return jsonify({"error": "ID фильма должен быть числом"}), 400
```

Если маршрут объявлен как `<int:movie_id>`, Flask сам вернёт 404 при нечисловом значении, поэтому для обработки 400 используется строковый параметр с ручной проверкой.

**4. Как вернуть 404 при отсутствии ресурса?**

```python
for movie in movies:
    if movie["id"] == movie_id:
        return jsonify(movie)
return jsonify({"error": "Фильм не найден"}), 404
```

**5. Как реализовать вложенный ресурс (актёры фильма)?**

```python
@app.route("/movies/<movie_id>/actors")
def get_movie_actors(movie_id):
    if not movie_id.isdigit():
        return jsonify({"error": "ID фильма должен быть числом"}), 400
    movie_id = int(movie_id)
    for movie in movies:
        if movie["id"] == movie_id:
            return jsonify({"movie": movie["title"], "actors": movie["actors"]})
    return jsonify({"error": "Фильм не найден"}), 404
```

**6. Как реализовать фильтрацию по категории (жанру)?**

```python
@app.route("/genres/<genre>/movies")
def get_movies_by_genre(genre):
    result = [m for m in movies if m["genre"].lower() == genre.lower()]
    return jsonify({"genre": genre, "count": len(result), "movies": result})
```

Регистронезависимое сравнение через `.lower()`.

**7. Как обработать 404 для несуществующего маршрута?**

```python
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Маршрут не найден"}), 404
```

**8. Как настроить автоматический перезапуск сервера?**

```python
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=3000, debug=True)
```

Флаг `debug=True` включает режим отладки и автоматический перезапуск при изменении кода.

**9. Почему важен порядок объявления маршрутов?**

Flask сопоставляет запрос с первым подходящим маршрутом. Более специфичные маршруты (`/movies/<id>/actors`) должны идти раньше общих (`/movies/<id>`), иначе общий маршрут перехватит запрос. В данном примере порядок корректен: `/movies` → `/movies/<movie_id>` → `/movies/<movie_id>/actors` → `/genres/<genre>/movies`.

## Вывод

В ходе лабораторной работы я освоила различные способы передачи данных через URL: параметры пути, query-параметры и их комбинации. Научилась строить гибкие маршруты во Flask, обрабатывать вложенные ресурсы и валидировать входные данные.

Для индивидуального задания (вариант 5, сущность «Фильмы») реализован REST-подобный API с полями `id`, `title`, `year`, `genre`, `actors`. Реализованы:

- 4 эндпоинта с параметрами пути: `/movies`, `/movies/<movie_id>`, `/movies/<movie_id>/actors`, `/genres/<genre>/movies`;
- обработка `400 Bad Request` при нечисловом `id`;
- обработка `404 Not Found` при отсутствии фильма и для несуществующих маршрутов;
- автоматический перезапуск сервера (`debug=True`).

Проверка выполнялась в браузере (все эндпоинты — GET). Все 4 эндпоинта работают корректно, возвращают ожидаемые коды ответов: 200 при успехе, 400 при невалидном ID, 404 при отсутствии ресурса или маршрута.

## Список использованных источников

1. Flask – Routing – https://flask.palletsprojects.com/en/latest/quickstart/#routing
2. Flask – Request – https://flask.palletsprojects.com/en/latest/api/#incoming-request-data
3. Flask – Error Handlers – https://flask.palletsprojects.com/en/latest/errorhandling/
4. Express – Routing – https://expressjs.com/en/guide/routing.html
5. HTTP-методы (MDN) – https://developer.mozilla.org/ru/docs/Web/HTTP/Methods
6. URL-параметры (MDN) – https://developer.mozilla.org/ru/docs/Learn/Common_questions/What_is_a_URL
7. REST API Tutorial – https://restfulapi.net/
8. Postman Learning Center – https://learning.postman.com/
9. Методические указания к лабораторной работе №3.