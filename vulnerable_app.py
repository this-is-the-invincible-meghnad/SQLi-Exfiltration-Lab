from flask import Flask, request, render_template_string
import sqlite3

app = Flask(__name__)

# Setup a mock database in memory
def init_db():
    conn = sqlite3.connect(':memory:', check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE users (id INTEGER, username TEXT, password TEXT, ssn TEXT)')
    cursor.execute("INSERT INTO users VALUES (1, 'admin', 'P@ssw0rd123', '999-00-1234')")
    cursor.execute("INSERT INTO users VALUES (2, 'alice', 'alice_secret', '111-22-3333')")
    cursor.execute("INSERT INTO users VALUES (3, 'bob', 'bob_secure', '444-55-6666')")
    return conn

db_conn = init_db()

@app.route('/')
def index():
    search_term = request.args.get('search', '')
    results = []
    
    if search_term:
        # FATAL VULNERABILITY: Raw string formatting in SQL
        query = f"SELECT username FROM users WHERE username LIKE '%{search_term}%'"
        try:
            cursor = db_conn.cursor()
            cursor.execute(query)
            results = cursor.fetchall()
        except Exception as e:
            return f"Database Error: {str(e)}"

    return render_template_string('''
        <h1>User Search Portal</h1>
        <form action="/" method="get">
            <input type="text" name="search" placeholder="Search by username...">
            <input type="submit" value="Search">
        </form>
        <ul>
        {% for row in results %}
            <li>User Found: {{ row[0] }}</li>
        {% endfor %}
        </ul>
    ''', results=results)

if __name__ == '__main__':
    app.run(port=5052)