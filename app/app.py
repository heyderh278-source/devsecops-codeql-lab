"""УЧЕБНОЕ приложение с НАМЕРЕННЫМИ уязвимостями. Не запускайте в публичной сети и не деплойте."""
import os
import sqlite3

from flask import Flask, request

app = Flask(__name__)

# [Secrets] ФИКТИВНЫЙ ключ в формате публичного примера из документации AWS — не настоящий.
API_KEY = "AKIAIOSFODNN7EXAMPLE"

db = sqlite3.connect(":memory:", check_same_thread=False)
db.execute("CREATE TABLE users (id INTEGER, name TEXT, role TEXT)")
db.execute("INSERT INTO users VALUES (1, 'alice', 'admin'), (2, 'bob', 'user')")


@app.route("/user")
def user():
    name = request.args.get("name", "")
    query = "SELECT * FROM users WHERE name = '" + name + "'"   # SQL-инъекция
    return str(db.execute(query).fetchall())


@app.route("/hello")
def hello():
    name = request.args.get("name", "guest")
    return "<h1>Hello " + name + "</h1>"                         # Reflected XSS


@app.route("/ping")
def ping():
    host = request.args.get("host", "localhost")
    os.system("ping -c 1 " + host)                               # Внедрение команд
    return "done"


if __name__ == "__main__":
    app.run(debug=True)                                          # Debug-режим Flask
