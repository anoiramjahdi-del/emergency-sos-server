import os
from flask import Flask, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)


# إنشاء قاعدة البيانات والجدول
def init_db():
    conn = sqlite3.connect('emergency.db')
    cursor = conn.cursor()
    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS alerts
                   (
                       id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       name
                       TEXT,
                       latitude
                       REAL,
                       longitude
                       REAL,
                       google_maps_link
                       TEXT,
                       timestamp
                       TEXT
                   )
                   ''')
    conn.commit()
    conn.close()


@app.route('/sos', methods=['POST'])
def receive_sos():
    data = request.get_json()
    if not data:
        return jsonify({"status": "error", "message": "No data received"}), 400

    name = data.get('name', 'شخص مجهول')
    lat = data.get('latitude')
    lng = data.get('longitude')

    if lat and lng:
        maps_link = f"https://www.google.com/maps?q={lat},{lng}"
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # حفظ ف قاعدة البيانات
        conn = sqlite3.connect('emergency.db')
        cursor = conn.cursor()
        cursor.execute('''
                       INSERT INTO alerts (name, latitude, longitude, google_maps_link, timestamp)
                       VALUES (?, ?, ?, ?, ?)
                       ''', (name, lat, lng, maps_link, current_time))
        conn.commit()
        conn.close()

        print(f"\n🚨 استغاثة جديدة مسجلة: {name} | 📍 {maps_link}")
        return jsonify({"status": "success", "message": "Saved successfully"}), 200
    return jsonify({"status": "error", "message": "Missing coordinates"}), 400


if __name__ == '__main__':
    init_db()
    # السيرفر السحابي كايحتاج يقرا البورت من البيئة المحيطة (Environment)
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)