from flask import Flask, render_template, request, jsonify
import mysql.connector

app = Flask(__name__)

# Database Configuration
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="siddhant@pass123",
    database="task_manager"
)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/tasks', methods=['GET', 'POST'])
def manage_tasks():
    cursor = db.cursor(dictionary=True)
    if request.method == 'POST':
        data = request.json
        # Logic: Blue dot for In Progress, Yellow for To Do
        color = "yellow" if data['status'] == 'To Do' else "blue"
        cursor.execute("INSERT INTO tasks (title, status, color_code) VALUES (%s, %s, %s)", 
                       (data['title'], data['status'], color))
        db.commit()
        return jsonify({"message": "Task added"}), 201
    
    cursor.execute("SELECT * FROM tasks")
    return jsonify(cursor.fetchall())


@app.route('/update_task/<int:task_id>', methods=['POST'])
def update_task(task_id):
    data = request.json
    new_status = data['status']
    
    # Logic for your custom color codes
    color = "yellow"
    if new_status == "In Progress": color = "blue"
    elif new_status == "Done": color = "green"
    elif new_status == "Blocked": color = "red"

    cursor = db.cursor()
    cursor.execute("UPDATE tasks SET status = %s, color_code = %s WHERE id = %s", 
                   (new_status, color, task_id))
    db.commit()
    return jsonify({"message": "Status updated"})

if __name__ == '__main__':
    app.run(debug=True)