# 🚀 Automated Web Email Sender (Python + Flask)

A modern, web-based Python application that automates sending professional bulk emails with your resume attached to hundreds of companies at once. It features a stunning glassmorphism dashboard, real-time progress checking, editable templates, and auto-resume capabilities.

---

## 🛠 Features

1. **Modern Web Interface**: Control everything from a beautiful web dashboard running locally.
2. **Bulk Emailing**: Reads `Software-Houses.xlsx` (or any custom Excel file) and sends emails automatically.
3. **Smart Attachments**: Attaches `Umer-Farooque-Resume.pdf` (or your chosen document) to every email.
4. **Editable Templates**: Customize your Subject and Body text straight from the UI. Features dynamic keywords like `{company_name}`.
5. **Session Saving**: Automatically remembers your settings, email, and app password for future visits.
6. **Live Progress Bar**: See exactly what is happening behind the scenes visually.
7. **CC Tracking**: Sends a copy to your personal email for verification. 
8. **Safe Testing Mode**: Includes a `testing_data.xlsx` file that lets you safely test the UI without spamming real software houses!

---

## ⚙️ Prerequisites & Setup

### 1. Install Python
- Go to [Python's official website](https://www.python.org/downloads/).
- Download the latest version for Windows.
- **CRITICAL STEP**: While installing, make sure to check the box that says **"Add Python to PATH"** at the bottom of the installation window before clicking "Install Now".

### 2. Generate Gmail App Password
You cannot use your normal Google Password to automate emails.
1. Go to your Google Account > Security.
2. Ensure **2-Step Verification** is turned ON.
3. Go to [App Passwords](https://myaccount.google.com/apppasswords).
4. Create a new App Password (name it "Python Script" or similar).
5. Copy the 16-character password provided. You will paste this directly into the Web Interface!

### 3. Install Required Libraries
Open **Command Prompt (CMD)** or **PowerShell** and run the following command to install the necessary libraries:
```cmd
pip install flask pandas openpyxl
```

---

## ▶️ Running the Application

You **MUST** start the server first before you can open the Web Dashboard!

### Step 1: Start the Server (Terminal)
1. Open **Command Prompt (CMD)** or **PowerShell**.
2. Navigate to your project folder:
   ```cmd
   cd "d:\PYTHON AUTOMATE EMAILS"
   ```
3. Run the Flask Web Server:
   ```cmd
   python app.py
   ```
4. You should see text saying `* Running on http://127.0.0.1:5000`. Leave this terminal open!

### Step 2: Open the Dashboard (Browser)
1. Open Google Chrome, Edge, or Firefox.
2. In the URL bar, type: **http://127.0.0.1:5000**
3. You will now see the beautiful Automated Email Sender!

---

## 🖥 Using the Web Interface

Once the Dashboard is open:
1. **Credentials**: Type your Gmail and the 16-character App Password.
2. **Files Name**: Type your target file name. (Use `Software-Houses.xlsx` for the real campaign, or `testing_data.xlsx` to just test the system). Make sure these exact files are in the same folder as the script.
3. **Start Row**: 
   - Type `0` to start sending from the very beginning of the Excel sheet.
   - If your internet disconnects or you hit a limit, type the row number where you left off (e.g., `450`) to resume!
4. **Hit Start Campaign!**

---

## 🛑 Important: Gmail Sending Limits

**Gmail has a strict daily limit of ~500 emails per day.**
When you run this script on a large Excel file containing thousands of emails, it **WILL** hit this limit eventually.

### How do you know the limit is reached?
If your terminal starts spamming:
> `reconnecting to the server`
Or the web dashboard says "Connection Failed / Sent limit reached".
This means Google has temporarily blocked your account from sending more emails (Error 5.4.5: Daily user sending quota exceeded).

### How to Resume Sending the Next Day?
1. Wait 24 hours. 
2. Open the Web Dashboard.
3. In the **"Start Row"** field, type the number where you left off (for example, if you sent 450 emails yesterday, type `450`).
4. Click Start. The script will skip the first 450 companies and continue perfectly!

---

## 📁 File Structure Overview

- `app.py`: The Main Flask Backend (RUN THIS FILE).
- `automate_emails.py`: The core engine that connects to Gmail.
- `templates/index.html`: The HTML structure of the Web UI.
- `static/style.css`: The beautiful CSS styling/animations.
- `static/script.js`: The frontend logic (saving data, animations, polling).
- `Software-Houses.xlsx`: Your database of companies and email addresses.
- `testing_data.xlsx`: A dummy database file for zero-risk testing.
- `Umer-Farooque-Resume.pdf`: Your resume.
