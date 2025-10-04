import imaplib
import email
from email.header import decode_header
from tkinter import messagebox
from bs4 import BeautifulSoup


class EmailClient:
    def __init__(self, imap_server, email_id, password):
        self.imap_server = imap_server
        self.email_id = email_id
        self.password = password
        self.conn = None
        self.use_dummy = False

    def login(self):

        if not self.email_id or not self.password:
            messagebox.showerror("Invalid Input", "Please enter both Email and App Password.")
            if messagebox.askyesno("Use Dummy Data?", "Do you want to continue with dummy data?"):
                self.use_dummy = True
                return False
            return False

        try:
            # Gmail requires IMAP over SSL (port 993)
            self.conn = imaplib.IMAP4_SSL(self.imap_server, 993)
            self.conn.login(self.email_id, self.password)
            return True
        except imaplib.IMAP4.error as e:
            messagebox.showerror("Login Failed",
                                 f"Authentication failed. Please check your Email/App Password.\n\nError: {e}")
            if messagebox.askyesno("Use Dummy Data?", "Do you want to continue with dummy data instead?"):
                self.use_dummy = True
                return False
            return False
        except Exception as e:
            messagebox.showerror("Login Failed", f"Unexpected error: {e}")
            return False

    def fetch_emails(self, start_date, end_date, limit=50):
        """Fetch emails between start_date and end_date with subject, sender, body"""
        if self.use_dummy:

            return [
                {
                    "name": "Dummy Sender",
                    "email": "dummy@example.com",
                    "subject": "Welcome to Dummy Mode",
                    "body": "This is sample dummy email body text.\n\nYou can search, open, and save me!",
                    "date": str(start_date),
                },
                {
                    "name": "System Alert",
                    "email": "alerts@example.com",
                    "subject": "Dummy Alert",
                    "body": "This is a dummy alert email body text.",
                    "date": str(end_date),
                },
            ]

        if not self.conn:
            return []

        self.conn.select("inbox")


        start_str = start_date.strftime("%d-%b-%Y")
        end_str = end_date.strftime("%d-%b-%Y")


        status, messages = self.conn.search(None, f'(SINCE "{start_str}" BEFORE "{end_str}")')
        if status != "OK":
            return []

        email_ids = messages[0].split()
        email_ids = email_ids[-limit:]  # Fetch only last N emails

        emails = []
        for eid in email_ids:
            res, msg_data = self.conn.fetch(eid, "(RFC822)")
            if res != "OK":
                continue

            msg = email.message_from_bytes(msg_data[0][1])


            subject, encoding = decode_header(msg.get("Subject", "No Subject"))[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding if encoding else "utf-8", errors="ignore")


            sender = msg.get("From", "N/A")
            if "<" in sender and ">" in sender:
                name = sender.split("<")[0].replace('"', "").strip()
                email_addr = sender.split("<")[1].replace(">", "").strip()
            else:
                name = sender
                email_addr = sender


            date = msg.get("Date", "N/A")


            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_dispo = str(part.get("Content-Disposition"))

                    if "attachment" in content_dispo:
                        continue

                    try:
                        payload = part.get_payload(decode=True)
                        if not payload:
                            continue

                        if content_type == "text/plain":
                            body = payload.decode("utf-8", errors="ignore")
                            break  # prefer plain text
                        elif content_type == "text/html" and not body:
                            html = payload.decode("utf-8", errors="ignore")
                            body = BeautifulSoup(html, "html.parser").get_text("\n", strip=True)
                    except:
                        continue
            else:
                payload = msg.get_payload(decode=True)
                if payload:
                    try:
                        if msg.get_content_type() == "text/plain":
                            body = payload.decode("utf-8", errors="ignore")
                        elif msg.get_content_type() == "text/html":
                            html = payload.decode("utf-8", errors="ignore")
                            body = BeautifulSoup(html, "html.parser").get_text("\n", strip=True)
                    except:
                        body = ""

            emails.append({
                "name": name,
                "email": email_addr,
                "subject": subject,
                "body": body,
                "date": date
            })

        return emails

    def logout(self):
        """Logout from Gmail IMAP"""
        if self.conn:
            try:
                self.conn.logout()
            except:
                pass
