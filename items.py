import db

def add_item(title, description, tahdet, user_id):
    sql = "INSERT INTO items (title, description, tahdet, user_id) VALUES (?, ?, ?, ?)"
    db.execute(sql, [title, description, tahdet, user_id])

def get_items():
    sql = "SELECT id, title FROM items ORDER BY id DESC"
    return db.query(sql, [])

def get_item(item_id):
    sql = """SELECT items.id, items.title, items.description, items.tahdet,
             users.id user_id, users.username
             FROM items, users
             WHERE items.user_id = users.id AND items.id = ?"""
    result = db.query(sql, [item_id])
    if result:
        return result[0]
    return None

def update_item(item_id, title, description, tahdet):
    sql = """UPDATE items SET title = ?, description = ?, tahdet = ? WHERE id = ?"""
    return db.execute(sql, [title, description, tahdet, item_id])
def get_all_classes():
    rows = db.query("SELECT title, value FROM classes ORDER BY id")
    classes = {}
    for row in rows:
        classes.setdefault(row["title"], []).append(row["value"])
    return classes

def get_classes(item_id):
    sql = "SELECT title, value FROM item_classes WHERE item_id = ? ORDER BY id"
    return db.query(sql, [item_id])

def set_classes(item_id, classes):
    db.execute("DELETE FROM item_classes WHERE item_id = ?", [item_id])
    sql = "INSERT INTO item_classes (item_id, title, value) VALUES (?, ?, ?)"
    for class_title, class_value in classes.items():
        db.execute(sql, [item_id, class_title, class_value])

def find_items(query):
    sql = """SELECT id, title FROM items
             WHERE title LIKE ? OR description LIKE ?
             ORDER BY id DESC"""
    like = "%" + query + "%"
    return db.query(sql, [like, like])

def remove_item(item_id):
    db.execute("DELETE FROM items WHERE id = ?", [item_id])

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



