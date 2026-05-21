from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'secretkey'

# ================= DATABASE =================
def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()

    conn.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        role TEXT
    )''')

    conn.execute('''CREATE TABLE IF NOT EXISTS score (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        nilai INTEGER
    )''')

    # 🔥 TAMBAHAN TABEL SOAL
    conn.execute('''CREATE TABLE IF NOT EXISTS soal (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pertanyaan TEXT,
        a TEXT,
        b TEXT,
        c TEXT,
        d TEXT,
        jawaban TEXT
    )''')

    conn.commit()
    conn.close()

init_db()

# ================= HOME =================
@app.route('/')
def home():
    return redirect('/pilih_login')

# ================= PILIH LOGIN =================
@app.route('/pilih_login')
def pilih_login():
    return render_template('pilih_login.html')

# ================= LOGIN ADMIN =================
@app.route('/login_admin', methods=['GET','POST'])
def login_admin():
    if request.method == 'POST':
        user = request.form['username']
        pw = request.form['password']

        conn = get_db()
        data = conn.execute(
            "SELECT * FROM users WHERE username=? AND password=? AND role='admin'",
            (user, pw)
        ).fetchone()

        if data:
            session['user'] = user
            session['role'] = 'admin'
            return redirect('/dashboard_admin')

    return render_template('login_admin.html')

# ================= LOGIN SISWA =================
@app.route('/login_siswa', methods=['GET','POST'])
def login_siswa():
    if request.method == 'POST':
        user = request.form['username']
        pw = request.form['password']

        conn = get_db()
        data = conn.execute(
            "SELECT * FROM users WHERE username=? AND password=? AND role='user'",
            (user, pw)
        ).fetchone()

        if data:
            session['user'] = user
            session['role'] = 'user'
            return redirect('/dashboard_siswa')

    return render_template('login_siswa.html')

# ================= DASHBOARD ADMIN =================
@app.route('/dashboard_admin')
def dashboard_admin():
    if session.get('role') != 'admin':
        return redirect('/')
    return render_template('dashboard_admin.html')

# ================= DASHBOARD SISWA =================
@app.route('/dashboard_siswa')
def dashboard_siswa():
    if session.get('role') != 'user':
        return redirect('/')
    return render_template('dashboard_siswa.html')

# ================= ADMIN (FIXED) =================
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if session.get('role') != 'admin':
        return redirect('/')

    conn = get_db()

    if request.method == 'POST':
        conn.execute(
            "INSERT INTO soal (pertanyaan,a,b,c,d,jawaban) VALUES (?,?,?,?,?,?)",
            (
                request.form['pertanyaan'],
                request.form['a'],
                request.form['b'],
                request.form['c'],
                request.form['d'],
                request.form['jawaban']
            )
        )
        conn.commit()

    soal = conn.execute("SELECT * FROM soal").fetchall()
    return render_template('admin.html', soal=soal)

# ================= GAME =================
@app.route('/game')
def game():
    if 'user' not in session:
        return redirect('/')
    return render_template('game.html')

# ================= SAVE SCORE =================
@app.route('/save_score', methods=['POST'])
def save_score():
    if 'user' not in session:
        return "Unauthorized"

    score = int(request.form['score'])

    conn = get_db()
    conn.execute(
        "INSERT INTO score (username, nilai) VALUES (?, ?)",
        (session['user'], score)
    )
    conn.commit()

    return "OK"

# ================= LEADERBOARD =================
@app.route('/leaderboard')
def leaderboard():
    conn = get_db()

    data = conn.execute("""
        SELECT username, MAX(nilai) as nilai
        FROM score
        GROUP BY username
        ORDER BY nilai DESC
    """).fetchall()

    return render_template('leaderboard.html', data=data)

# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# ================= RUN =================
if __name__ == '__main__':
    app.run(debug=True)
if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
