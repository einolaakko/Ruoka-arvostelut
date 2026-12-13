import math
import re
import secrets
import sqlite3

from flask import Flask
from flask import abort, flash, redirect, render_template, request, session
import markupsafe

import config
import items
import users

app = Flask(__name__)
app.secret_key = config.secret_key

PAGE_SIZE = 10


def require_login():
    if "user_id" not in session:
        abort(403)


def check_csrf():
    token = session.get("csrf_token")
    if not token or request.form.get("csrf_token") != token:
        abort(403)


def form_id(name):
    value = request.form.get(name, "")
    if not re.fullmatch("[0-9]+", value):
        abort(403)
    return int(value)


def get_own_item(item_id):
    item = items.get_item(item_id)
    if not item:
        abort(404)
    if item["user_id"] != session["user_id"]:
        abort(403)
    return item


def parse_item_form():
    title = request.form["title"].strip()
    description = request.form["description"].strip()
    stars = request.form["stars"]
    if not title or len(title) > 50:
        abort(403)
    if not description or len(description) > 1000:
        abort(403)
    if stars not in ("1", "2", "3", "4", "5"):
        abort(403)

    all_classes = items.get_all_classes()
    chosen = {}
    for entry in request.form.getlist("classes"):
        if not entry:
            continue
        class_title, _, class_value = entry.partition(":")
        if class_value not in all_classes.get(class_title, []):
            abort(403)
        if class_title in chosen:
            abort(403)
        chosen[class_title] = class_value
    return title, description, int(stars), list(chosen.items())


@app.template_filter()
def show_lines(content):
    content = str(markupsafe.escape(content))
    content = content.replace("\n", "<br />")
    return markupsafe.Markup(content)


@app.route("/")
@app.route("/<int:page>")
def index(page=1):
    page_count = max(math.ceil(items.item_count() / PAGE_SIZE), 1)
    if page < 1:
        return redirect("/1")
    if page > page_count:
        return redirect("/" + str(page_count))
    page_items = items.get_items(page, PAGE_SIZE)
    return render_template("index.html", page=page, page_count=page_count, items=page_items)


@app.route("/user/<int:user_id>")
def show_user(user_id):
    user = users.get_user(user_id)
    if not user:
        abort(404)
    return render_template("show_user.html", user=user, items=users.get_items(user_id),
                           stats=users.get_stats(user_id))


@app.route("/find_item")
def find_item():
    query = request.args.get("query")
    if query:
        results = items.find_items(query)
    else:
        query = ""
        results = []
    return render_template("find_item.html", query=query, results=results)


@app.route("/item/<int:item_id>")
def show_item(item_id):
    item = items.get_item(item_id)
    if not item:
        abort(404)
    return render_template("show_item.html", item=item, classes=items.get_classes(item_id),
                           comments=items.get_comments(item_id))


@app.route("/new_item")
def new_item():
    require_login()
    return render_template("new_item.html", classes=items.get_all_classes())


@app.route("/create_item", methods=["POST"])
def create_item():
    require_login()
    check_csrf()
    title, description, stars, classes = parse_item_form()
    item_id = items.add_item(title, description, stars, session["user_id"], classes)
    return redirect("/item/" + str(item_id))


@app.route("/edit_item/<int:item_id>")
def edit_item(item_id):
    require_login()
    item = get_own_item(item_id)
    item_classes = {row["title"]: row["value"] for row in items.get_classes(item_id)}
    return render_template("edit_item.html", item=item, classes=item_classes,
                           all_classes=items.get_all_classes())


@app.route("/update_item", methods=["POST"])
def update_item():
    require_login()
    check_csrf()
    item_id = form_id("item_id")
    get_own_item(item_id)
    title, description, stars, classes = parse_item_form()
    items.update_item(item_id, title, description, stars, classes)
    return redirect("/item/" + str(item_id))


@app.route("/remove_item/<int:item_id>", methods=["GET", "POST"])
def remove_item(item_id):
    require_login()
    item = get_own_item(item_id)

    if request.method == "GET":
        return render_template("remove_item.html", item=item)

    check_csrf()
    if "remove" in request.form:
        items.remove_item(item_id)
        return redirect("/")
    return redirect("/item/" + str(item_id))


@app.route("/create_comment", methods=["POST"])
def create_comment():
    require_login()
    check_csrf()
    content = request.form["content"].strip()
    if not content or len(content) > 1000:
        abort(403)
    item_id = form_id("item_id")
    if not items.get_item(item_id):
        abort(404)
    items.add_comment(item_id, session["user_id"], content)
    return redirect("/item/" + str(item_id))


@app.route("/register")
def register():
    return render_template("register.html")


@app.route("/create", methods=["POST"])
def create():
    """Create a user account."""
    username = request.form["username"]
    password1 = request.form["password1"]
    password2 = request.form["password2"]
    if not username or len(username) > 20:
        flash("ERROR: the username must be 1-20 characters long")
        return redirect("/register")
    if len(password1) < 8 or len(password1) > 100:
        flash("ERROR: the password must be 8-100 characters long")
        return redirect("/register")
    if password1 != password2:
        flash("ERROR: the passwords do not match")
        return redirect("/register")

    try:
        users.create_user(username, password1)
    except sqlite3.IntegrityError:
        flash("ERROR: the username is already taken")
        return redirect("/register")

    flash("Account created, you can now log in")
    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form["username"]
    password = request.form["password"]
    user_id = users.check_login(username, password)
    if not user_id:
        flash("ERROR: wrong username or password")
        return redirect("/login")

    session["user_id"] = user_id
    session["username"] = username
    session["csrf_token"] = secrets.token_hex(16)
    return redirect("/")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
