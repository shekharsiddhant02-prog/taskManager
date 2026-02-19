from flask import Flask, render_template, request, jsonify
import mysql.connector
import os

app = Flask(__name__)

# --- Database Ignition Module ---
def get_db_connection():
    # Priority 1: Railway Remote Environment Variables
    # Priority 2: Your Local Machine Defaults
    return mysql.connector.connect(
        host=os.getenv("MYSQLHOST", "localhost"),
        user=os.getenv("MYSQLUSER", "root"),
        password=os.getenv("MYSQLPASSWORD", "siddhant@pass123"),
        database=os.getenv("MYSQLDATABASE", "task_manager"),
        port=int(os.getenv("MYSQLPORT", 3306))
    )

def init_db():
    """Ensures the table exists in the fresh remote database."""
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            status ENUM('To Do', 'In Progress', 'Blocked', 'Done') DEFAULT 'To Do',
            color_code VARCHAR(20)
        )
    """)
    db.commit()
    cursor.close()
    db.close()

# Initialize the database table before the first request
init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/tasks', methods=['GET', 'POST'])
def manage_tasks():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    
    if request.method == 'POST':
        data = request.json
        # Logic: Yellow for To Do, Blue for WIP, Green for Done
        color = "yellow"
        if data['status'] == 'In Progress': color = "blue"
        elif data['status'] == 'Done': color = "green"
        
        cursor.execute("INSERT INTO tasks (title, status, color_code) VALUES (%s, %s, %s)", 
                       (data['title'], data['status'], color))
        db.commit()
        cursor.close()
        db.close()
        return jsonify({"message": "Task added"}), 201
    
    cursor.execute("SELECT * FROM tasks")
    tasks = cursor.fetchall()
    cursor.close()
    db.close()
    return jsonify(tasks)

@app.route('/update_task/<int:task_id>', methods=['POST'])
def update_task(task_id):
    db = get_db_connection()
    data = request.json
    new_status = data['status']
    
    # Status Color Logic
    color = "yellow"
    if new_status == "In Progress": color = "blue"
    elif new_status == "Done": color = "green"
    elif new_status == "Blocked": color = "red"

    cursor = db.cursor()
    cursor.execute("UPDATE tasks SET status = %s, color_code = %s WHERE id = %s", 
                   (new_status, color, task_id))
    db.commit()
    cursor.close()
    db.close()
    return jsonify({"message": "Status updated"})

if __name__ == '__main__':
    # Railway sets a PORT environment variable, we must use it
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)