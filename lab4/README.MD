# Лабораторная работа №4. Основы SQL и работа с SQLite

**Студент:** Осипенко Юлия Юрьевна
**Группа:** ПИЖ-б-о-25-1
**Вариант:** 5
**Сущность:** Фильмы (`movies`)
**Поля для сортировки:** `title`, `year`
**Поля для группировки:** `director`
**Технология:** Python + `sqlite3`
**Уровень:** Базовый

---

## Содержание

- [Лабораторная работа №4. Основы SQL и работа с SQLite](#лабораторная-работа-4-основы-sql-и-работа-с-sqlite)
  - [Содержание](#содержание)
  - [Цель работы](#цель-работы)
  - [Теоретическое обоснование](#теоретическое-обоснование)
  - [Выполнение практического примера](#выполнение-практического-примера)
    - [Код сервера](#код-сервера)
    - [Вывод в терминале](#вывод-в-терминале)
  - [Выполнение индивидуального задания](#выполнение-индивидуального-задания)
    - [Задание](#задание)
    - [Код скрипта](#код-скрипта)
    - [Вывод в терминале](#вывод-в-терминале-1)
  - [Контрольные вопросы (базовый уровень)](#контрольные-вопросы-базовый-уровень)
  - [Вывод](#вывод)
  - [Список использованных источников](#список-использованных-источников)

---

## Цель работы

Освоить базовые операции SQL. Научиться создавать таблицы, наполнять их данными, выполнять выборку, обновление и удаление записей. Понять разницу между SQL-запросами и работой с данными в памяти. Научиться использовать SQLite в качестве локальной СУБД для прототипирования и обучения.

---

## Теоретическое обоснование

**SQL (Structured Query Language)** — декларативный язык структурированных запросов для работы с реляционными базами данных. Он позволяет создавать таблицы и схемы (DDL), манипулировать данными (DML: `INSERT`, `SELECT`, `UPDATE`, `DELETE`), управлять доступом (DCL) и транзакциями (TCL). Ключевая идея SQL: программист описывает, *что* нужно получить, а СУБД сама решает, *как* это выполнить оптимально.

**SQLite** — встроенная реляционная СУБД, которая хранит всю базу в одном файле и не требует отдельного сервера. Это идеальный вариант для учебных задач: не нужно устанавливать сервер, настраивать пользователей и открывать порты. Синтаксис SQL в SQLite практически идентичен PostgreSQL и MySQL, поэтому полученные навыки легко переносятся. Ограничения SQLite: нет конкурентной записи, нет сетевого доступа, ограниченное масштабирование.

**Основные команды**, используемые в работе: DDL — `CREATE TABLE` с ограничениями `PRIMARY KEY`, `AUTOINCREMENT`, `NOT NULL`, `DEFAULT`; DML — `INSERT INTO ... VALUES`, `SELECT ... FROM ... WHERE ...`, `UPDATE ... SET ... WHERE ...`, `DELETE FROM ... WHERE ...`. Фильтрация выполняется через `WHERE` (`=`, `!=`, `>`, `<`, `>=`, `<=`, `LIKE`, `IS NULL`, `AND/OR/NOT`); сортировка и ограничение — через `ORDER BY ... ASC/DESC` и `LIMIT n OFFSET m`; агрегация — через `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`. Для защиты от SQL-инъекций используются параметризованные запросы с `?`-плейсхолдерами.

---

## Выполнение практического примера

### Код сервера

В качестве практического примера используется базовый скрипт из методических материалов (таблица `cities`). Скрипт демонстрирует полный CRUD-цикл и все основные возможности SQLite.

**Файл `db.js`:**

```js
const Database = require('better-sqlite3');
const db = new Database('lab4.db');

// ============== СОЗДАНИЕ ТАБЛИЦЫ ==============
db.exec(`
CREATE TABLE IF NOT EXISTS cities (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  population INTEGER,
  country TEXT DEFAULT 'Россия',
  area REAL
)
`);

// ============== ОЧИСТКА (для повторного запуска) ==============
db.exec('DELETE FROM cities');

// ============== INSERT - ВСТАВКА ==============
const insert = db.prepare(`
  INSERT INTO cities (name, population, country, area)
  VALUES (?, ?, ?, ?)
`);
insert.run('Москва',           13000000, 'Россия',    2561);
insert.run('Санкт-Петербург',   5600000, 'Россия',    1439);
insert.run('Новосибирск',       1600000, 'Россия',     505);
insert.run('Екатеринбург',      1500000, 'Россия',    1112);
insert.run('Казань',            1250000, 'Россия',     425);
insert.run('Алматы',            2000000, 'Казахстан',  682);
console.log('Данные вставлены');

// ========== SELECT - ВЫБОРКА ==========
console.log('\n--- Все города ---');
console.log(db.prepare('SELECT * FROM cities').all());

console.log('\n--- Города с населением > 1.5 млн ---');
console.log(db.prepare('SELECT * FROM cities WHERE population > ?').all(1500000));

console.log('\n--- Сортировка по населению (убывание) ---');
console.log(db.prepare('SELECT * FROM cities ORDER BY population DESC').all());

console.log('\n--- Первые 3 города ---');
console.log(db.prepare('SELECT * FROM cities LIMIT 3').all());

// ========== UPDATE - ОБНОВЛЕНИЕ ==========
db.prepare('UPDATE cities SET population = ? WHERE id = ?').run(13500000, 1);
console.log('\nГород id=1 обновлён');

// ========== DELETE - УДАЛЕНИЕ ==========
db.prepare('DELETE FROM cities WHERE id = ?').run(6);
console.log('Город id=6 удалён');

// ========== АГРЕГАЦИЯ ==========
console.log('\n--- Статистика ---');
const stats = db.prepare(`
  SELECT
    COUNT(*)        AS total,
    SUM(population) AS totalPopulation,
    AVG(population) AS avgPopulation,
    MAX(population) AS maxPopulation,
    MIN(population) AS minPopulation
  FROM cities
`).get();
console.log(stats);

// ========== ПОИСК ==========
console.log('\n--- Поиск по подстроке "бург" ---');
console.log(db.prepare('SELECT * FROM cities WHERE name LIKE ?').all('%бург%'));

// Закрытие БД
db.close();
```


## Выполнение индивидуального задания

### Задание

**Вариант 5. Сущность «Фильмы» (`movies`)**
Поля для сортировки: `title`, `year`
Поля для группировки: `director` (в базовом уровне не используется)

**Схема таблицы `movies`:**

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Уникальный идентификатор |
| `title` | `TEXT NOT NULL` | Название фильма |
| `director` | `TEXT NOT NULL` | Режиссёр фильма |
| `year` | `INTEGER` | Год выпуска |

**Базовый уровень:** Создать БД SQLite с одной таблицей для своей сущности. Выполнить INSERT - минимум 5 записей. Выполнить SELECT * - все записи, SELECT с WHERE - фильтрация по одному полю, UPDATE - обновить одну запись, DELETE - удалить одну запись.

### Код скрипта

**Файл `db.py`:**

```python
import sqlite3

conn = sqlite3.connect('lab4.db')
cursor = conn.cursor()

# 1. Создание таблицы movies (id, title, director, year)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        director TEXT NOT NULL,
        year INTEGER
    )
''')
print('--- 1. Таблица movies создана ---')

# Очистка таблицы и сброс счётчика id перед повторным запуском
cursor.execute('DELETE FROM movies')
cursor.execute('DELETE FROM sqlite_sequence WHERE name="movies"')

# 2. INSERT — добавление 5 записей
movies_list = [
    ('Начало', 'Кристофер Нолан', 2010),
    ('Интерстеллар', 'Кристофер Нолан', 2014),
    ('Криминальное чтиво', 'Квентин Тарантино', 1994),
    ('Матрица', 'Лана и Лилли Вачовски', 1999),
    ('Паразиты', 'Пон Джун-хо', 2019)
]
cursor.executemany(
    'INSERT INTO movies (title, director, year) VALUES (?, ?, ?)',
    movies_list
)
print('--- 2. Вставлено 5 записей (INSERT) ---')

# 3. SELECT * — выборка всех записей
print('\n--- 3. Все фильмы (SELECT *) ---')
cursor.execute('SELECT * FROM movies')
for row in cursor.fetchall():
    print(row)

# 4. SELECT с WHERE — фильтрация по режиссёру
print('\n--- 4. Фильмы Кристофера Нолана (WHERE) ---')
cursor.execute('SELECT * FROM movies WHERE director = ?', ('Кристофер Нолан',))
for row in cursor.fetchall():
    print(row)

# 5. UPDATE — обновление одной записи
cursor.execute('UPDATE movies SET year = ? WHERE id = ?', (2011, 1))
print('\n--- 5. Обновлён год фильма id=1 (UPDATE) ---')
cursor.execute('SELECT * FROM movies WHERE id = 1')
print(cursor.fetchone())

# 6. DELETE — удаление одной записи
cursor.execute('DELETE FROM movies WHERE id = ?', (4,))
print('\n--- 6. Удалён фильм id=4 (DELETE) ---')
cursor.execute('SELECT * FROM movies')
for row in cursor.fetchall():
    print(row)

conn.commit()
conn.close()
print('\n=== БД закрыта ===')
```

### Вывод в терминале

![Результат](./src/resul.png)

---

## Контрольные вопросы (базовый уровень)

**1. Что такое SQL? Для чего он используется?**
SQL (Structured Query Language) — декларативный язык для работы с реляционными БД. Используется для создания схем (DDL), манипулирования данными (DML), управления доступом (DCL) и транзакциями (TCL). Программист описывает, *что* нужно получить, а СУБД решает, *как* это выполнить.

**2. Что такое SQLite? Чем отличается от PostgreSQL/MySQL?**
SQLite — встроенная реляционная СУБД, хранящая всю БД в одном файле. Не требует сервера, настройки пользователей и сетевого доступа. PostgreSQL/MySQL — серверные СУБД с сетевым доступом, конкурентной записью, ролями и репликацией. SQLite проще и идеален для прототипов и обучения; PostgreSQL/MySQL — для промышленных нагрузок.

**3. Какие основные типы данных в SQLite?**
`INTEGER` (целые), `REAL` (числа с плавающей точкой), `TEXT` (строки), `BLOB` (бинарные данные), `NULL` (отсутствие значения). SQLite использует динамическую типизацию — типы не проверяются строго, но для читаемости и совместимости лучше их соблюдать.

**4. Как создать таблицу? Что такое PRIMARY KEY?**
```sql
CREATE TABLE movies (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  director TEXT NOT NULL,
  year INTEGER
);
```

PRIMARY KEY — первичный ключ, уникальный идентификатор строки. Обеспечивает уникальность и используется для связи с другими таблицами. AUTOINCREMENT автоматически увеличивает значение при вставке.

**5. Как вставить данные? Что делает INSERT?**
sql INSERT INTO movies (title, director, year) VALUES (?, ?, ?); 
INSERT добавляет новую строку в таблицу. Можно вставить несколько строк сразу, перечислив их через запятую после VALUES или используя executemany() в Python.

**6. Как выбрать все данные из таблицы?**
SELECT * FROM movies; — звёздочка означает «все колонки», FROM movies — источник данных.

**7. Как выбрать данные с условием? Что такое WHERE?**
sql SELECT * FROM movies WHERE director = 'Кристофер Нолан'; 
WHERE — фильтр строк. Поддерживает операторы =, !=/<>, >, <, >=, <=, LIKE, IS NULL, а также AND/OR/NOT.

**8. Как обновить данные? Что делает UPDATE?**
sql UPDATE movies SET year = 2011 WHERE id = 1; 
UPDATE изменяет значения указанных полей в строках, удовлетворяющих WHERE. Без WHERE обновятся все строки — надо быть осторожным.

**9. Как удалить данные? Что делает DELETE?**
sql DELETE FROM movies WHERE id = 4; 
DELETE удаляет строки, удовлетворяющие условию. DELETE FROM movies; без WHERE удалит все строки, но оставит таблицу и её схему.

**10. Что такое AUTOINCREMENT?**
Атрибут столбца-первичного ключа в SQLite: при вставке новой строки значение автоматически увеличивается на 1 от предыдущего максимального. Гарантирует уникальность id и избавляет от необходимости указывать ключ вручную.

**11. Как отсортировать данные? Что делает ORDER BY?**
SELECT * FROM movies ORDER BY title ASC; — по возрастанию; ORDER BY year DESC — по убыванию. ORDER BY задаёт порядок строк в результате. Можно сортировать по нескольким полям через запятую: ORDER BY director ASC, year DESC.

**12. Как ограничить количество строк? Что такое LIMIT и OFFSET?**
LIMIT n возвращает не более n строк. OFFSET m пропускает первые m строк — используется для пагинации. Пример: LIMIT 3 OFFSET 3 — вторая страница по 3 записи.

**13. Как реализовать поиск по подстроке? Что такое LIKE?**
SELECT * FROM movies WHERE title LIKE '%Нач%'; — % означает «любое количество символов». LIKE ищет по шаблону. _ — ровно один символ.

**14. Какие агрегатные функции вы знаете?**
COUNT() — количество строк, SUM() — сумма, AVG() — среднее, MIN()/MAX() — минимум/максимум. Применяются ко всему набору строк или к группам при GROUP BY.

**15. Как избежать SQL-инъекций? Что такое параметризованные запросы?**
SQL-инъекция — внедрение SQL-кода через входные данные (например, '; DROP TABLE movies; --). Защита — параметризованные запросы: cursor.execute('SELECT * FROM movies WHERE title = ?', (user_input,)). Плейсхолдер ? экранирует входные данные на уровне драйвера БД. Именно так сделано во всех запросах ЛР.

**Вывод**

В ходе работы были освоены базовые операции SQL на примере SQLite. В практическом примере разобрана таблица cities, а в индивидуальном задании реализована работа с таблицей movies на Python: создание схемы с ограничениями (PRIMARY KEY, AUTOINCREMENT, NOT NULL), вставка данных, выборка (SELECT *, фильтрация через WHERE), обновление записей (UPDATE) и удаление (DELETE).

**Список использованных источников**

1. Официальная документация SQLite — sqlite.org
2. SQLite Download — sqlite.org
3. Документация модуля sqlite3 (Python) — python.org
4. Документация better-sqlite3 — github.com
5. Учебник по SQL (SQLBolt) — sqlbolt.com
6. Методические материалы к ЛР №4 «Основы SQL и работа с SQLite».