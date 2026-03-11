from flask import Flask, render_template, request, jsonify
import pandas as pd
import threading
import os
import json
from datetime import datetime, timedelta
from automate_emails import send_bulk_email

app = Flask(__name__)
STATE_FILE = "state.json"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    return {"last_row_index": 454, "last_run_time": None}

def save_state(last_row, last_run_time=None):
    state = load_state()
    state["last_row_index"] = last_row
    if last_run_time:
        state["last_run_time"] = last_run_time.isoformat()
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f)

# Global state to track progress
progress = {
    "status": "Idle",
    "total": 0,
    "sent": 0,
    "last_row_index": load_state()["last_row_index"],
    "is_running": False,
    "error": None
}

def bg_send_emails(config):
    global progress
    progress["is_running"] = True
    progress["status"] = "Reading Excel file..."
    
    try:
        df = pd.read_excel(config['excel_path'])
        start_row = int(config['start_row'])
        progress["last_row_index"] = start_row
        if start_row > 0 and start_row < len(df):
            df = df.iloc[start_row:]
            
        companies = []
        for index, row in df.iterrows():
            contact = str(row.get("CONTACT", "")).strip()
            if contact and contact.lower() != 'nan' and '@' in contact:
                company = {}
                company_name = str(row.get("COMPANY (only KHI branch listing)", "Company")).strip()
                if company_name.lower() == 'nan': company_name = "Hiring Team"
                company["name"] = company_name
                company["emails"] = [e.strip() for e in contact.split(',') if '@' in e]
                if company["emails"]:
                    company["row_index"] = index
                    companies.append(company)
                    
        progress["total"] = len(companies)
        progress["status"] = f"Found {len(companies)} valid companies. Dispatching emails..."
        
        def email_sent_callback(company_obj):
            global progress
            progress["sent"] += 1
            progress["last_row_index"] = company_obj["row_index"] + 1 # Point to next row
            progress["status"] = f"Sent {progress['sent']} / {progress['total']} emails..."
            save_state(progress["last_row_index"])

        # Call the existing script function
        send_bulk_email(
            sender_email=config['email'],
            password=config['password'],
            companies=companies,
            cc_emails=[config['cc_email']] if config.get('cc_email') else [],
            attachment_path=config['resume_path'],
            subject_template=config.get('subject'),
            body_template=config.get('body_template'),
            callback=email_sent_callback
        )
        
        progress["status"] = "Completed successfully!"
        save_state(progress["last_row_index"], datetime.now())
        
    except Exception as e:
        progress["status"] = "Error occurred."
        progress["error"] = str(e)
        
    finally:
        progress["is_running"] = False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start', methods=['POST'])
def start_campaign():
    global progress
    if progress["is_running"]:
        return jsonify({"success": False, "message": "Campaign is already running!"})
        
    state = load_state()
    if state.get("last_run_time"):
        last_run = datetime.fromisoformat(state["last_run_time"])
        next_run = last_run + timedelta(hours=24)
        if datetime.now() < next_run:
            diff = next_run - datetime.now()
            hours, remainder = divmod(diff.seconds, 3600)
            minutes, _ = divmod(remainder, 60)
            return jsonify({
                "success": False, 
                "message": f"Wait! You can send more emails after {hours}h {minutes}m."
            })

    data = request.json
    
    # Reset progress
    progress["status"] = "Initializing..."
    progress["total"] = 0
    progress["sent"] = 0
    progress["error"] = None
    
    # Start thread
    thread = threading.Thread(target=bg_send_emails, args=(data,))
    thread.daemon = True
    thread.start()
    
    return jsonify({"success": True, "message": "Campaign started!"})

@app.route('/status')
def get_status():
    return jsonify(progress)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
