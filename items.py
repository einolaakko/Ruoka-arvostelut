import db


def get_all_classes():
    rows = db.query("SELECT title, value FROM classes ORDER BY id")
    classes = {}
    for row in rows:
        classes.setdefault(row["title"], []).append(row["value"])
    return classes


def add_classes(item_id, classes):
    sql = "INSERT INTO item_classes (item_id, title, value) VALUES (?, ?, ?)"
    for class_title, class_value in classes:
        db.execute(sql, [item_id, class_title, class_value])


def get_classes(item_id):
    sql = "SELECT title, value FROM item_classes WHERE item_id = ? ORDER BY id"
    return db.query(sql, [item_id])


def add_item(title, description, tahdet, user_id, classes):
    sql = "INSERT INTO items (title, description, tahdet, user_id) VALUES (?, ?, ?, ?)"
    db.execute(sql, [title, description, tahdet, user_id])
    item_id = db.last_insert_id()
    add_classes(item_id, classes)
    return item_id


def item_count():
    return db.query("SELECT COUNT(*) FROM items")[0][0]


def get_items(page, page_size):
    sql = "SELECT id, title FROM items ORDER BY id DESC LIMIT ? OFFSET ?"
    return db.query(sql, [page_size, page_size * (page - 1)])


def get_item(item_id):
    sql = """SELECT items.id, items.title, items.description, items.tahdet,
                    users.id user_id, users.username
             FROM items JOIN users ON items.user_id = users.id
             WHERE items.id = ?"""
    result = db.query(sql, [item_id])
    return result[0] if result else None


def update_item(item_id, title, description, tahdet, classes):
    sql = "UPDATE items SET title = ?, description = ?, tahdet = ? WHERE id = ?"
    db.execute(sql, [title, description, tahdet, item_id])
    db.execute("DELETE FROM item_classes WHERE item_id = ?", [item_id])
    add_classes(item_id, classes)


def remove_item(item_id):
    db.execute("DELETE FROM items WHERE id = ?", [item_id])


def find_items(query):
    sql = """SELECT id, title FROM items
             WHERE title LIKE ? OR description LIKE ?
             ORDER BY id DESC"""
    like = "%" + query + "%"
    return db.query(sql, [like, like])


def add_comment(item_id, user_id, content):
    sql = """INSERT INTO comments (item_id, user_id, content, sent_at)
             VALUES (?, ?, ?, datetime('now'))"""
    db.execute(sql, [item_id, user_id, content])


def get_comments(item_id):
    sql = """SELECT comments.content, comments.sent_at, users.id user_id, users.username
             FROM comments JOIN users ON comments.user_id = users.id
             WHERE comments.item_id = ?
             ORDER BY comments.id"""
    return db.query(sql, [item_id])
