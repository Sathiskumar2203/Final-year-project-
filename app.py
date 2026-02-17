from flask import Flask, request, jsonify
import numpy as np
import pandas as pd
import joblib
import requests
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

bot_token = "8042550599:AAEFILnmwIjT3nudRM1ZBpqq78ZKc391-ZE"
chat_id = "2057472489"

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message}
    requests.post(url, json=payload)

xgb_model = joblib.load("xgb_model.pkl")
svm_model = joblib.load("svm_model.pkl")
scaler = joblib.load("scaler.pkl")

X_columns = ['temperature', 'pressure', 'vibration', 'humidity', 'equipment', 'location']

def determine_risk_level(feature_values):
    temperature, pressure, vibration, humidity, equipment, location = feature_values

    risk_score = sum([
        1 if 51 <= temperature <= 70 else 2 if temperature > 70 else 0,
        1 if 31 <= pressure <= 60 else 2 if pressure > 60 else 0,
        1 if 0.31 <= vibration <= 0.7 else 2 if vibration > 0.7 else 0,
        1 if 41 <= humidity <= 70 else 2 if humidity > 70 else 0,
        1 if equipment == 1 else 2 if equipment == 2 else 0,
        1 if location == 1 else 2 if location == 2 else 0
    ])

    return "Low" if risk_score <= 3 else "Medium" if risk_score <= 6 else "High"


@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        inputs = [float(data[col]) for col in X_columns]

        new_data_scaled = scaler.transform(pd.DataFrame([inputs], columns=X_columns))
        new_xgb_pred = xgb_model.predict_proba(new_data_scaled)[:, 1].reshape(-1, 1)

        final_probability = svm_model.predict_proba(new_xgb_pred)[:, 1]
        final_prediction = svm_model.predict(new_xgb_pred)

        status = "Failure" if final_prediction[0] == 1 else "No Failure"
        risk_level = determine_risk_level(inputs)

        send_telegram_message(f"🚨 Equipment Status: {status} | Risk Level: {risk_level}")

        return jsonify({"status": status, "risk_level": risk_level})

    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)
