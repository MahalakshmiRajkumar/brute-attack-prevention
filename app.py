import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, request, jsonify, render_template
import joblib
import pandas as pd
import time

logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)

# Load models
decision_tree_model = joblib.load('decision_tree_model.joblib')
random_forest_model = joblib.load('random_forest_model.joblib')
gradient_boost_model = joblib.load('gradient_boosting_model.joblib')

# Email credentials
EMAIL_ADDRESS = "astroflyerg1@gmail.com"
EMAIL_PASSWORD = "ncra kvpm ndpy wnjf"

authenticated_users = {
    "jeevan": "007",
    "bathri": "008",
    "harsha": "010",
    "hari": "011",
    "maha": "012"
}

failed_attempts = {}
last_attempt_time = {}
timer_started = {}  # To track if the 60-second timer has started
THRESHOLD_FAILED_ATTEMPTS = 5
THRESHOLD_TIME_BETWEEN_ATTEMPTS = 10  # Adjusted to 10 seconds
THRESHOLD_NETWORK_TRAFFIC = 300
TIMEOUT_DURATION = 60  # 60-second timeout

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    username = request.form.get('username')
    password = request.form.get('password')
    network_traffic = 200
    current_time = time.time()
    ip_address = request.remote_addr  # Get the user's IP address

    if username in last_attempt_time:
        time_since_last_attempt = current_time - last_attempt_time[username]
    else:
        time_since_last_attempt = THRESHOLD_TIME_BETWEEN_ATTEMPTS + 1

    # Reset failed attempts if login is successful
    if username in authenticated_users and authenticated_users[username] == password:
        failed_attempts[username] = 0
        timer_started[username] = False
        last_attempt_time[username] = current_time
        return jsonify({'result': 'Login successful!'}), 200

    # Increment failed attempts and update attempt time
    failed_attempts[username] = failed_attempts.get(username, 0) + 1
    last_attempt_time[username] = current_time

    # If it's the fifth failed attempt, start the 60-second timer
    if failed_attempts[username] == THRESHOLD_FAILED_ATTEMPTS:
        if username not in timer_started or not timer_started[username]:
            timer_started[username] = True
            send_email_notification(username, ip_address)  # Notify via email
            return jsonify({
                'result': 'Last attempt failed. You have 60 seconds to try again.'
            }), 403

    # Check if the 60-second timer has expired
    if failed_attempts[username] >= THRESHOLD_FAILED_ATTEMPTS and timer_started.get(username):
        elapsed_time = current_time - last_attempt_time[username]
        if elapsed_time > TIMEOUT_DURATION:
            return jsonify({'result': 'Your time has expired. Access denied.'}), 403

    # Trigger model prediction only after reaching the failed attempts threshold
    if failed_attempts[username] >= THRESHOLD_FAILED_ATTEMPTS:
        data = {
            'Failed Attempts': failed_attempts[username],
            'Network Traffic (bytes)': network_traffic,
            'Time Between Attempts': time_since_last_attempt,
        }
        features = pd.DataFrame([data])

        expected_features = decision_tree_model.feature_names_in_
        for feature in expected_features:
            if feature not in features.columns:
                features[feature] = 0

        features = features[expected_features]

        try:
            # Make predictions
            dt_prediction = decision_tree_model.predict(features)[0]
            rf_prediction = random_forest_model.predict(features)[0]
            gb_prediction = gradient_boost_model.predict(features)[0]

            if dt_prediction == 1 or rf_prediction == 1 or gb_prediction == 1:
                send_email_notification(username, ip_address)  # Notify via email
                return jsonify({
                    'result': 'User blocked due to detected brute force!',
                    'model_decisions': {
                        'Decision Tree': int(dt_prediction),
                        'Random Forest': int(rf_prediction),
                        'Gradient Boosting': int(gb_prediction)
                    }
                }), 403
            else:
                failed_attempts[username] = 0

        except Exception as e:
            logging.error("Prediction failed: %s", e)
            return jsonify({'error': 'Prediction failed'}), 500

    return jsonify({'result': 'Invalid credentials!'}), 401

def send_email_notification(username, ip_address):
    try:
        # Prepare the email
        subject = f"User Blocked: {username}"
        body = f"""
        Alert: The user '{username}' has been blocked due to suspected brute force activity.
        
        Details:
        - Username: {username}
        - IP Address: {ip_address}
        
        Please investigate this activity.
        """
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = EMAIL_ADDRESS
        msg['Subject'] = subject

        # Attach the email body
        msg.attach(MIMEText(body, 'plain'))

        # Send the email
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
        
        logging.info("Email notification sent successfully.")
    except Exception as e:
        logging.error(f"Failed to send email: {e}")

if __name__ == '__main__':
    app.run(debug=True)
