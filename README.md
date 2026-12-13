# Ruoka arvostelut

A Flask web application where users share and discuss reviews of food and dishes.

## Features

- Create an account, log in and log out
- Add, edit and remove your own reviews (title, description, 1-5 stars)
- Classify each review with several classes (meal, cuisine, price level)
- Browse all reviews on the front page (10 reviews per page)
- Search reviews by a keyword in the title or description
- Comment on reviews
- User pages with statistics (number of reviews, number of comments, average stars)
  and a list of the user's reviews

## Installing and running

1. Clone the repository and go to its folder.
2. Install Flask:
   ```
   pip install flask
   ```
3. Create the database and add the selectable classes:
   ```
   sqlite3 database.db < schema.sql
   sqlite3 database.db < init.sql
   ```
4. Create a file `config.py` with a secret key (it is not stored in the repository):
   ```
   python3 -c "import secrets; print('secret_key = \"' + secrets.token_hex(16) + '\"')" > config.py
   ```
5. Start the application:
   ```
   flask run
   ```
6. Open http://127.0.0.1:5000

## Testing the application

1. Open "Register", create a user (password at least 8 characters) and log in.
2. Click "New review", fill in the title, description, stars and classes, and send the form.
3. On the review page, add a comment, then try "Edit" and change the classes.
4. Use the search on the front page with a word from your review.
5. Click your username to see your user page and its statistics.
6. Register a second user and check that you cannot edit or remove the first user's
   reviews (also not by opening `/edit_item/1` directly).
7. Remove a review and check that it disappears from the front page and from search.

## Large amount of data

The application was tested with `seed.py`, which creates a database with

- 1,000 users
- 100,000 reviews (and 200,000 class selections)
- 1,000,000 comments

**Tested page:** a review page, `/item/<id>`, which loads the comments of the review.

| Setup | Load time |
|---|---|
| Without index | X.XX s |
| With index `idx_comments_item` on `comments (item_id)` | 0.XX s |

Without the index SQLite has to read all 1,000,000 comments to find the comments of one
review. With the index it goes straight to the matching rows.
The same kind of index is used on `items (user_id)` for the user page,
on `comments (user_id)` for the comment statistics, and on `item_classes (item_id)`.

The front page uses pagination (10 reviews per page), so the amount of reviews does not
slow it down.

## Other notes

- Passwords are stored as hashes, forms are protected with a CSRF token, and all SQL
  commands use parameters.
- The application uses no JavaScript and no libraries other than Flask.
- The Pylint report is in `pylint-report.md`.
