from flask import Flask, jsonify, request
import mysql.connector

app = Flask(__name__)

# Database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="yourpassword",
    database="blood_db"
)

cursor = db.cursor(dictionary=True)

# 🩸 Get all blood centers
@app.route('/centers', methods=['GET'])
def get_centers():
    cursor.execute("SELECT * FROM centers")
    data = cursor.fetchall()
    return jsonify(data)

# 📍 Add new center
@app.route('/add_center', methods=['POST'])
def add_center():
    data = request.json

    name = data['name']
    lat = data['latitude']
    lng = data['longitude']
    address = data['address']

    query = "INSERT INTO centers (name, latitude, longitude, address) VALUES (%s, %s, %s, %s)"
    cursor.execute(query, (name, lat, lng, address))
    db.commit()

    return jsonify({"message": "Center added successfully"})

# 🔍 Find nearby centers (basic)
@app.route('/nearby', methods=['GET'])
def nearby():
    user_lat = float(request.args.get('lat'))
    user_lng = float(request.args.get('lng'))

    query = """
    SELECT *, 
    (6371 * acos(
        cos(radians(%s)) * cos(radians(latitude)) *
        cos(radians(longitude) - radians(%s)) +
        sin(radians(%s)) * sin(radians(latitude))
    )) AS distance
    FROM centers
    ORDER BY distance
    LIMIT 5;
    """

    cursor.execute(query, (user_lat, user_lng, user_lat))
    result = cursor.fetchall()

    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)
    app.run(host='0.0.0.0', port=5000)