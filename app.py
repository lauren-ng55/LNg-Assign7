from flask import Flask, render_template, request, redirect, url_for, abort
import sqlite3

app = Flask(__name__)
DATABASE = "bookstore.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def get_categories(conn):
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM category
        ORDER BY categoryName
        """)
    
    categories = cursor.fetchall()
    return categories

@app.route("/", methods=["GET"])
def home():
    conn = get_db_connection()
    categories = get_categories(conn)
    conn.close()

    return render_template("index.html", categories=categories)

@app.route("/category", methods=["GET"])
def category():
    category_id = request.args.get("categoryId", type=int)

    if category_id is None:
        abort(404)

    conn = get_db_connection()
    categories = get_categories(conn)

    cursor = conn.cursor()
    
    cursor.execute(
        """
        SELECT *
        FROM category
        WHERE categoryId = ?
        """, (category_id,))
    chosen_category = cursor.fetchone()

    if chosen_category is None:
        conn.close()
        abort(404)

    cursor.execute(
        """
        SELECT *
        FROM book
        WHERE categoryId = ?
        ORDER BY title
        """, (category_id,))
    books = cursor.fetchall()

    conn.close()

    return render_template(
        "category.html",
        categories=categories,
        chosenCategory=chosen_category,
        books=books,
        searchTerm=None,
        nothingFound=False
    )

@app.route("/search", methods=["POST"])
def search():
    term = request.form.get("search", "").strip()

    conn = get_db_connection()
    categories = get_categories(conn)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM book
        WHERE lower(title) LIKE lower(?)
        ORDER BY title
        """, (f"%{term}%",))
    books = cursor.fetchall()

    conn.close()

    return render_template(
        "category.html",
        categories=categories,
        chosenCategory=None,
        books=books,
        searchTerm=term,
        nothingFound=(len(books) == 0)
    )

@app.route("/book", methods=["GET"])
def book_detail():
    book_id = request.args.get("bookId", type=int)

    if book_id is None:
        abort(404)

    conn = get_db_connection()
    categories = get_categories(conn)
    
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT book.*, category.categoryName
        FROM book
        JOIN category ON book.categoryId = category.categoryId
        WHERE book.bookId = ?
        """, (book_id,))
    book = cursor.fetchone()

    conn.close()

    if book is None:
        abort(404)

    return render_template(
        "book_detail.html",
        book=book,
        categories=categories
    )

@app.route("/read-now", methods=["GET"])
def read_now():
    conn = get_db_connection()
    categories = get_categories(conn)
    
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT *
        FROM book
        WHERE readNow = 1
        ORDER BY title
        """
    )
    books = cursor.fetchall()

    conn.close()

    return render_template(
        "category.html",
        categories=categories,
        chosenCategory=None,
        books=books,
        searchTerm=None,
        nothingFound=(len(books) == 0)
    )

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")

