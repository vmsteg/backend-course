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
