import secrets

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for

from bank.database import connect
from bank.services import Bank, BankError

app = Flask(__name__)
app.config.update(SECRET_KEY=secrets.token_hex(32), DATABASE="bank.db")


def bank():
    if "bank" not in g:
        g.bank = Bank(connect(app.config["DATABASE"]))
    return g.bank


@app.teardown_appcontext
def close(_):
    if "bank" in g:
        g.bank.conn.close()


@app.before_request
def csrf_check():
    session.setdefault("token", secrets.token_hex(16))
    if request.method == "POST" and request.form.get("token") != session["token"]:
        abort(400)


@app.template_filter("money")
def money(paise):
    return f"₹{paise / 100:,.2f}"


def account_number(text):
    if not (text.isdecimal() and len(text) < 10):
        raise BankError("Account number must be digits.")
    return int(text)


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        try:
            acc = account_number(request.form["acc_no"])
            bank().login(acc, request.form["pin"])
            session["acc"] = acc
            return redirect(url_for("dashboard"))
        except BankError as e:
            flash(str(e), "error")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            acc = bank().create_account(request.form["name"], request.form["pin"])
            flash(f"Account created. Your account number is {acc}.", "ok")
            return redirect(url_for("home"))
        except BankError as e:
            flash(str(e), "error")
    return render_template("register.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    acc = session.get("acc")
    if not acc:
        return redirect(url_for("home"))
    if request.method == "POST":
        try:
            action, amount = request.form["action"], request.form["amount"]
            if action == "deposit":
                bank().deposit(acc, amount)
            elif action == "withdraw":
                bank().withdraw(acc, amount)
            elif action == "transfer":
                bank().transfer(acc, account_number(request.form["target"]), amount)
            else:
                abort(400)
            flash(f"{action.title()} successful.", "ok")
        except BankError as e:
            flash(str(e), "error")
        return redirect(url_for("dashboard"))
    name = bank().conn.execute("SELECT name FROM accounts WHERE acc_no = ?", (acc,)).fetchone()
    if not name:
        session.clear()
        return redirect(url_for("home"))
    return render_template("dashboard.html", acc=acc, name=name[0],
                           balance=bank().balance(acc), rows=bank().history(acc))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run()
