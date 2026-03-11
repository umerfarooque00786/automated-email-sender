import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import threading
import time
import os

# Import the email sending function from our main script
try:
    from automate_emails import send_bulk_email
except ImportError:
    pass  # We'll handle this manually if needed

class EmailAutomationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Automated Email Sender")
        self.root.geometry("600x650")
        self.root.configure(bg="#f4f4f4")
        
        # Variables
        self.excel_path = tk.StringVar()
        self.resume_path = tk.StringVar()
        self.sender_email = tk.StringVar(value="00.umer786@gmail.com")
        self.password = tk.StringVar(value="kugfjecqxjmjjzzk")
        self.cc_email = tk.StringVar(value="umerfarooqkk4@gmail.com")
        self.start_row = tk.IntVar(value=454)  # Default to 454 based on limits
        
        self.create_widgets()

    def create_widgets(self):
        style = ttk.Style()
        style.configure("TLabel", background="#f4f4f4", font=("Arial", 10))
        style.configure("TButton", font=("Arial", 10, "bold"))
        
        # --- Header ---
        header = tk.Label(self.root, text="Email Automation System", font=("Arial", 16, "bold"), bg="#f4f4f4", fg="#333")
        header.pack(pady=15)
        
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # --- Credentials ---
        ttk.Label(frame, text="Credentials", font=("Arial", 12, "bold")).grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        ttk.Label(frame, text="Gmail Address:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(frame, textvariable=self.sender_email, width=40).grid(row=1, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(frame, text="App Password:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(frame, textvariable=self.password, width=40, show="*").grid(row=2, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(frame, text="CC Email:").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Entry(frame, textvariable=self.cc_email, width=40).grid(row=3, column=1, sticky=tk.W, pady=5)
        
        # --- Files Selection ---
        ttk.Label(frame, text="Files & Settings", font=("Arial", 12, "bold")).grid(row=4, column=0, sticky=tk.W, pady=(20, 10))
        
        # Excel
        ttk.Label(frame, text="Excel File (.xlsx):").grid(row=5, column=0, sticky=tk.W, pady=5)
        excel_entry = ttk.Entry(frame, textvariable=self.excel_path, width=30, state='readonly')
        excel_entry.grid(row=5, column=1, sticky=tk.W, pady=5)
        ttk.Button(frame, text="Browse", command=self.browse_excel).grid(row=5, column=1, sticky=tk.E, pady=5)
        
        # Resume
        ttk.Label(frame, text="Resume (.pdf):").grid(row=6, column=0, sticky=tk.W, pady=5)
        resume_entry = ttk.Entry(frame, textvariable=self.resume_path, width=30, state='readonly')
        resume_entry.grid(row=6, column=1, sticky=tk.W, pady=5)
        ttk.Button(frame, text="Browse", command=self.browse_resume).grid(row=6, column=1, sticky=tk.E, pady=5)
        
        # Start Row
        ttk.Label(frame, text="Start Row (Skip Sent):").grid(row=7, column=0, sticky=tk.W, pady=5)
        ttk.Entry(frame, textvariable=self.start_row, width=10).grid(row=7, column=1, sticky=tk.W, pady=5)
        
        # --- Progress ---
        self.status_var = tk.StringVar(value="Ready.")
        status_label = ttk.Label(self.root, textvariable=self.status_var, font=("Arial", 10, "italic"))
        status_label.pack(pady=5)
        
        self.progress = ttk.Progressbar(self.root, orient="horizontal", length=400, mode="indeterminate")
        self.progress.pack(pady=10)
        
        # --- Start Button ---
        self.start_btn = tk.Button(self.root, text="Start Sending Emails", bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), command=self.start_process_thread)
        self.start_btn.pack(pady=20, ipadx=10, ipady=5)

    def browse_excel(self):
        filename = filedialog.askopenfilename(title="Select Companies Excel", filetypes=(("Excel files", "*.xlsx"), ("All files", "*.*")))
        if filename:
            self.excel_path.set(filename)

    def browse_resume(self):
        filename = filedialog.askopenfilename(title="Select Resume PDF", filetypes=(("PDF files", "*.pdf"), ("All files", "*.*")))
        if filename:
            self.resume_path.set(filename)

    def start_process_thread(self):
        if not self.excel_path.get() or not self.resume_path.get() or not self.sender_email.get() or not self.password.get():
            messagebox.showerror("Missing Information", "Please fill all fields and select both files.")
            return
            
        self.start_btn.config(state=tk.DISABLED, bg="#9E9E9E")
        self.progress.start(10)
        self.status_var.set("Reading Excel and filtering valid emails...")
        
        threading.Thread(target=self.run_automation, daemon=True).start()

    def run_automation(self):
        try:
            # 1. Read Excel
            df = pd.read_excel(self.excel_path.get())
            start_idx = self.start_row.get()
            
            if start_idx > 0 and start_idx < len(df):
                df = df.iloc[start_idx:]
                
            companies = []
            for index, row in df.iterrows():
                try:
                    contact = str(row.get("CONTACT", "")).strip()
                    if contact and contact.lower() != 'nan' and '@' in contact:
                        company = {}
                        company_name = str(row.get("COMPANY (only KHI branch listing)", "Company")).strip()
                        if company_name.lower() == 'nan': company_name = "Hiring Team"
                        company["name"] = company_name
                        company["emails"] = [e.strip() for e in contact.split(',') if '@' in e]
                        if company["emails"]:
                            companies.append(company)
                except Exception as e:
                    print(f"Error on row {index}: {e}")
                    
            if not companies:
                self.finish("No valid emails found to send.", success=False)
                return
                
            self.status_var.set(f"Loaded {len(companies)} companies. Starting email dispatcher...")
            
            from automate_emails import send_bulk_email
            
            # This calls the actual sending function from automate_emails.py
            send_bulk_email(
                sender_email=self.sender_email.get(),
                password=self.password.get(),
                companies=companies,
                cc_emails=[self.cc_email.get()] if self.cc_email.get() else [],
                attachment_path=self.resume_path.get()
            )
            
            self.finish("Script finished successfully. Emails sent!", success=True)
            
        except Exception as e:
            self.finish(f"Error occurred: {str(e)}", success=False)

    def finish(self, msg, success=True):
        self.progress.stop()
        self.status_var.set(msg)
        self.start_btn.config(state=tk.NORMAL, bg="#4CAF50")
        if success:
            messagebox.showinfo("Success", msg)
        else:
            messagebox.showerror("Error/Interrupted", msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = EmailAutomationApp(root)
    
    # Pre-load files if they exist in the same directory
    if os.path.exists("Software-Houses.xlsx"):
        app.excel_path.set(os.path.abspath("Software-Houses.xlsx"))
    if os.path.exists("Umer-Farooque-Resume.pdf"):
        app.resume_path.set(os.path.abspath("Umer-Farooque-Resume.pdf"))
        
    root.mainloop()
