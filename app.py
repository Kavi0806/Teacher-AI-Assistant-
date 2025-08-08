from flask import Flask, request, jsonify
import mysql.connector
import bcrypt

app = Flask(__name__)

# MySQL database connection details
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",  # Default XAMPP MySQL user
        password="",  # Default XAMPP MySQL password is empty
        database="ai_teacher_assistant"
    )

@app.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()  # Get the JSON data sent from the frontend
    email = data.get("email")
    password = data.get("password")
    confirm_password = data.get("confirm_password")

    # Ensure passwords match
    if password != confirm_password:
        return jsonify({"message": "Passwords do not match"}), 400

    # Hash the password before storing it
    hashed_pw = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    # Insert the user into the database
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute("INSERT INTO users (email, password, user_type) VALUES (%s, %s, %s)",
                       (email, hashed_pw, "staff"))  # Default user type as 'staff'
        db.commit()
        return jsonify({"message": "User created successfully!"}), 201
    except mysql.connector.Error as err:
        return jsonify({"message": f"Error: {err}"}), 500

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    user_type = data.get("user_type")

    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()

    if user and bcrypt.checkpw(password.encode("utf-8"), user[2].encode("utf-8")):
        return jsonify({"message": f"Login successful as {user_type}", "user_type": user_type}), 200
    else:
        return jsonify({"message": "Invalid credentials"}), 401

if __name__ == "__main__":
    app.run(debug=True)
