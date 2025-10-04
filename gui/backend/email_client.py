import imaplib
import email
from email.header import decode_header
from tkinter import messagebox


class EmailClient:
    def __init__(self, imap_server, email_id, password):
        self.imap_server = imap_server
        self.email_id = email_id
        self.password = password
        self.conn = None
        self.use_dummy = False   # flag to switch to dummy data

    def login(self):
        """Login to Gmail IMAP using SSL + App Password"""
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
        if not self.conn:
            return []

        self.conn.select("inbox")

        # Convert dates for IMAP
        start_str = start_date.strftime("%d-%b-%Y")
        end_str = end_date.strftime("%d-%b-%Y")

        # Gmail IMAP query: SINCE start_date BEFORE end_date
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

            # ---- Subject ----
            subject, encoding = decode_header(msg.get("Subject", "No Subject"))[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding if encoding else "utf-8", errors="ignore")

            # ---- From ----
            sender = msg.get("From", "N/A")
            if "<" in sender and ">" in sender:
                name = sender.split("<")[0].replace('"', "").strip()
                email_addr = sender.split("<")[1].replace(">", "").strip()
            else:
                name = sender
                email_addr = sender

            # ---- Date ----
            date = msg.get("Date", "N/A")

            # ---- Body ----
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_dispo = str(part.get("Content-Disposition"))

                    if content_type == "text/plain" and "attachment" not in content_dispo:
                        try:
                            body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                        except:
                            try:
                                body = part.get_payload(decode=True).decode(errors="ignore")
                            except:
                                body = ""
                        break
            else:
                try:
                    body = msg.get_payload(decode=True).decode("utf-8", errors="ignore")
                except:
                    try:
                        body = msg.get_payload(decode=True).decode(errors="ignore")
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
