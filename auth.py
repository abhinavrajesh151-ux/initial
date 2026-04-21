from flask import Blueprint, request, session, redirect, url_for, flash, render_template
from flask_login import login_user, logout_user, login_required
from .models import User

auth = Blueprint("auth", __name__)


@auth.route("/login", methods=["POST", "GET"])
def login():

    if request.method == "POST":
        role = request.form.get("role")
        password = request.form.get("password")

        user = User(role)

        if password == user.passwd:
            login_user(user, remember=True)
            session["role"] = role
            if role == "Manager":
                return redirect(url_for("views.dashboard"))
            elif role == "Cashier":
                return redirect(url_for("views.billing"))
        else:
            flash("Incorrect password, try again!!", category="error")

    return render_template("login.html", is_login=True)


@auth.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
