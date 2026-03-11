import smtplib
import ssl
from email.message import EmailMessage
from email.mime.application import MIMEApplication
import pandas as pd
import time


def send_bulk_email(sender_email, password, companies, cc_emails, attachment_path=None, subject_template=None, body_template=None, callback=None):

    context = ssl.create_default_context()
    server = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context)


    server.login(sender_email, password)
    
    for company in companies:
        company_name = company["name"]
        
        # Use custom templates if provided
        if subject_template:
            subject = subject_template.replace("{company_name}", company_name)
        else:
            subject = f"Application for Software Engineer Position – Umer Farooque"
            
        if body_template:
            body = body_template.replace("{company_name}", company_name)
        else:
            body = generateBody(company_name)

        for email in company["emails"]:
            try:
                msg = EmailMessage()
                msg.set_content(body)
                msg["From"] = sender_email
                msg["To"] = email
                msg["Subject"] = subject
                if cc_emails:
                    msg["CC"] = ",".join(cc_emails)

                if attachment_path:
                    with open(attachment_path, 'rb') as attachment_file:
                        pdf_data = attachment_file.read()
                        msg.add_attachment(pdf_data, maintype='application', subtype='pdf', filename="Umer-Farooque-Resume.pdf")

                server.send_message(msg)
                print("Sent email to " + email)
            except:
                try:
                    server.quit()
                except:
                    pass
                finally:
                    time.sleep(5)
                    context = ssl.create_default_context()
                    server = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context)
                    server.login(sender_email, password)
                    print("reconnecting to the server")
                continue
        
        if callback:
            callback(company)

    server.quit()

def generateBody(company_name):
    body = f"""Dear Hiring Team at {company_name},

I hope this email finds you well. My name is Umer Farooque, and I am writing to express my interest in any available Software Engineer or Developer positions at your esteemed company.

I have a strong background in software development and I am eager to contribute my skills to your team. Please find my resume attached for your consideration.

I would love the opportunity to discuss how my experience aligns with your team's needs.

Best Regards,
Umer Farooque
00.umer786@gmail.com
"""
    return body

if __name__ == "__main__":
    sender_email = '00.umer786@gmail.com'
    password = 'kugfjecqxjmjjzzk'  # Gmail App Password
    
    cc_emails = [
        "umerfarooqkk4@gmail.com"
    ]
    
    df = pd.read_excel("Software-Houses.xlsx")
    df = df.iloc[454:]  # Resuming from row 454 (after Dawaai.pk) so it doesn't send duplicate emails and remove this line to start from the beginning
    attachment_path = "./Umer-Farooque-Resume.pdf"  
    
    companies = []
    
    for index, row in df.iterrows():
        contact = str(row["CONTACT"]).strip()
        if contact and contact.lower() != 'nan' and '@' in contact:
            company = {}
            company["name"] = str(row["COMPANY (only KHI branch listing)"]).strip()
            company["emails"] = [e.strip() for e in contact.split(',') if '@' in e]
            if company["emails"]:
                companies.append(company)
    
    print(f"Total companies with emails: {len(companies)}")
    
    send_bulk_email(sender_email, password, companies, cc_emails, attachment_path)

