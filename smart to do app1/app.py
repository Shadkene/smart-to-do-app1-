from flask import Flask, render_template, request, redirect, session, jsonify
from database import connect_db, init_db
import heapq

app = Flask(__name__)
app.secret_key = "secret123"

@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect('/login')

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, task, priority, deadline, completed FROM tasks WHERE user_id=?", (session['user_id'],))
    tasks = cursor.fetchall()
    conn.close()

    priority_queue = []
    for task in tasks:
        heapq.heappush(priority_queue, (task[2], task))

    sorted_tasks = [heapq.heappop(priority_queue)[1] for _ in range(len(priority_queue))]

    return render_template("index.html", tasks=sorted_tasks)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template("register.html")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session['user_id'] = user[0]
            return redirect('/')

    return render_template("login.html")

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/add_task', methods=['POST'])
def add_task():
    data = request.json
    task = data['task']
    priority = data['priority']
    deadline = data['deadline']

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (user_id, task, priority, deadline) VALUES (?, ?, ?, ?)",
        (session['user_id'], task, priority, deadline)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Task added"})

@app.route('/complete_task/<int:task_id>', methods=['POST'])
def complete_task(task_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET completed=1 WHERE id=?", (task_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Completed"})

@app.route('/delete_task/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Deleted"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)