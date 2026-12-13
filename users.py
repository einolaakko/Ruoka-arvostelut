from werkzeug.security import check_password_hash, generate_password_hash

import db


def get_user(user_id):
    sql = "SELECT id, username FROM users WHERE id = ?"
    result = db.query(sql, [user_id])
    return result[0] if result else None


def get_items(user_id):
    sql = "SELECT id, title FROM items WHERE user_id = ? ORDER BY id DESC"
    return db.query(sql, [user_id])


def get_stats(user_id):
    sql = """SELECT (SELECT COUNT(*) FROM items WHERE user_id = ?) item_count,
                    (SELECT COUNT(*) FROM comments WHERE user_id = ?) comment_count,
                    (SELECT ROUND(AVG(tahdet), 1) FROM items WHERE user_id = ?) average_tahdet"""
    return db.query(sql, [user_id, user_id, user_id])[0]


def create_user(username, password):
    password_hash = generate_password_hash(password)
    sql = "INSERT INTO users (username, password_hash) VALUES (?, ?)"
    db.execute(sql, [username, password_hash])


def check_login(username, password):
    sql = "SELECT id, password_hash FROM users WHERE username = ?"
    result = db.query(sql, [username])
    if result and check_password_hash(result[0]["password_hash"], password):
        return result[0]["id"]
    return None
