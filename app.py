"""Demonstração local. As identidades e os registros são fictícios."""
import csv
import io
import secrets
import sqlite3
from contextlib import closing

from flask import Flask, Response, abort, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config.update(SECRET_KEY=secrets.token_hex(32), SESSION_COOKIE_SAMESITE="Strict",
                  TRUSTED_HOSTS=["127.0.0.1", "localhost"], SESSION_COOKIE_HTTPONLY=True,
                  PERMANENT_SESSION_LIFETIME=1800,
                  MAX_CONTENT_LENGTH=8192)
# Contas públicas para demonstrar os dois níveis de acesso.
USERS = {name: generate_password_hash(password) for name, password in
         [("gestao", "EstoqueDemo!26"), ("consulta", "VerDemo!26")]}

SEED = [
    (1, "Unidade Ipê", "Kit de treinamento", 7, 10),
    (2, "Unidade Ipê", "Material educativo", 60, 50),
    (3, "Unidade Jasmim", "Kit de treinamento", 14, 12),
    (4, "Unidade Jasmim", "Material educativo", 25, 60),
    (5, "Unidade Orquídea", "Kit de treinamento", 3, 10),
    (6, "Unidade Orquídea", "Material educativo", 32, 40),
]


def records():
    """Reconstrói a base sintética com os ajustes desta sessão."""
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE items (
            id INTEGER PRIMARY KEY, area TEXT, item TEXT,
            amount INTEGER CHECK(amount >= 0), target INTEGER CHECK(target > 0)
        )""")
        db.executemany("INSERT INTO items VALUES (?, ?, ?, ?, ?)", SEED)
        for key, value in session.get("changes", {}).items():
            db.execute("UPDATE items SET amount=? WHERE id=?", (value, int(key)))
        area = request.args.get("area", "")
        return db.execute("""SELECT *, MAX(target - amount, 0) AS metric
            FROM items WHERE ?='' OR area=? ORDER BY metric DESC, id""",
                          (area, area)).fetchall()


@app.after_request
def protect_response(response):
    response.headers.update({
        "Cache-Control": "no-store, private",
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "no-referrer",
        "Content-Security-Policy": "default-src 'self'; script-src 'none'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
    })
    return response


@app.before_request
def protect():
    if request.routing_exception is not None:
        return None  # Let Flask reject invalid hosts before redirecting to login.
    if request.method == "POST" and ("csrf" not in session or not secrets.compare_digest(
            session["csrf"].encode(), request.form.get("csrf", "").encode())):
        abort(400)
    if request.endpoint not in ("login", "static") and "user" not in session:
        return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    session.setdefault("csrf", secrets.token_hex(16))
    if request.method == "POST":
        user = request.form.get("user", "")
        if user in USERS and check_password_hash(USERS[user], request.form.get("password", "")):
            session.clear()
            session.update(user=user, csrf=secrets.token_hex(16))
            return redirect("/")
        return render_template("demo.html", error=True), 401
    return render_template("demo.html")


@app.get("/")
def dashboard():
    rows = records()
    return render_template("demo.html", rows=rows, areas=sorted({r[1] for r in SEED}),
                           area=request.args.get("area", ""), total=sum(r["amount"] for r in rows),
                           count=sum(r["metric"] > 0 for r in rows))


@app.post("/edit/<int:key>")
def edit(key):
    if session["user"] != "gestao":
        abort(403)
    limit = next((9999 for r in SEED if r[0] == key), None)
    value = request.form.get("amount", type=int)
    if limit is None or value is None or not 0 <= value <= limit:
        abort(400)
    session["changes"] = {**session.get("changes", {}), str(key): value}
    return redirect("/")


@app.get("/relatorio.csv")
def export():
    output = io.StringIO()
    writer = csv.writer(output, delimiter=";")
    writer.writerow(["Unidade", "Insumo", "Saldo", "Estoque mínimo", "Repor"])
    for row in records():
        writer.writerow(tuple(row)[1:])
    return Response("\ufeff" + output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=decidiu-demo.csv"})


@app.post("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5052)
