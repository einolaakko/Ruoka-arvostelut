# Ruoka arvostelut

A Flask web application where users share and discuss reviews of food and dishes.

## Features

- Create an account, log in and log out
- Add, edit and remove your own reviews (title, description, 1-5 stars)
- Classify each review with several classes (meal, cuisine, price level)
- Browse all reviews on the front page (10 reviews per page)
- Search reviews by a keyword in tmdhe title or description
- Comment on reviews
- User pages with statistics (number of reviews, number of comments, average stars)
  and a list of the user's reviews

## Installing and running

1. Clone the repository and go to its folder.
   ```
   git clone #paste link
   ```
2. Install Flask:
   ```
   pip install flask
   ```
3. Create the database and add the selectable classes:
   ```
   sqlite3 database.db < schema.sql
   sqlite3 database.db < init.sql
   ```

4. Start the application:
   ```
   flask run


