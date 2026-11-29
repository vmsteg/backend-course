
from flask import Flask, jsonify

app = Flask(__name__)

# ДАННЫЕ О ФИЛЬМАХ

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

# 1. ПОЛУЧЕНИЕ ВСЕХ ФИЛЬМОВ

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

# 2. ПОЛУЧЕНИЕ ФИЛЬМА ПО ID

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

# 3. ПОЛУЧЕНИЕ АКТЕРОВ ФИЛЬМА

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


# 4. ПОЛУЧЕНИЕ ФИЛЬМОВ ПО ЖАНРУ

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

# ОБРАБОТКА ОШИБКИ 404

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Маршрут не найден"
    }), 404


# ЗАПУСК СЕРВЕРА

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=3000,
        debug=True
    )
