import re
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


# ================= TEXT CLEANING =================
def clean_text(text):
    if not text:
        return ""

    # 1. Remove any existing formal prefixes to prevent "double-prefixing"
    prefixes = [
        r"The student has formally reported the following issue:\s*",
        r"The student has reported the following issue:\s*",
        r"A formal concern has been raised by the student regarding departmental matters\..*address the underlying issue\.\s*",
        r"A sanitized formal concern has been raised:\s*"
    ]
    for p in prefixes:
        text = re.sub(p, "", text, flags=re.IGNORECASE)

    # 2. "Autocorrect" style replacement dictionary
    autocorrect = {
        "stupid": "unwise",
        "idiot": "individual",
        "worst": "sub-optimal",
        "damn": "very",
        "shit": "matter",
        "useless": "ineffective",
        "fuck": "disregard",
        "bastard": "person",
        "bitch": "individual",
        "crap": "issue",
        "bloody": "quite",
        "nonsense": "incorrect information",
        "garbage": "unreliable"
    }

    # 3. Perform word-by-word replacement
    words = text.split()
    cleaned_words = []
    contains_vulgar = False

    for word in words:
        # Strip punctuation for detection
        clean_word = re.sub(r'[^\w\s]', '', word).lower()
        if clean_word in autocorrect:
            contains_vulgar = True
            # Replace while keeping punctuation if it was there
            replacement = autocorrect[clean_word]
            # Restore punctuation and case
            word_pattern = re.compile(re.escape(clean_word), re.IGNORECASE)
            word = word_pattern.sub(replacement, word)
            
        cleaned_words.append(word)

    final_text = " ".join(cleaned_words).strip()
    
    # Ensure it ends with a period
    if final_text and not final_text.endswith(('.', '!', '?')):
        final_text += "."

    # 4. Return with a SINGLE formal prefix
    if contains_vulgar:
        return f"A sanitized formal concern has been raised: {final_text.capitalize()}"
    
    return f"The student has formally reported the following issue: {final_text.capitalize()}"


# ================= EMAIL CONFIG =================
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password"


def send_email(to_email, subject, message):
    try:
        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = to_email
        msg["Subject"] = subject

        msg.attach(MIMEText(message, "plain"))

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, to_email, msg.as_string())
        server.quit()

    except Exception as e:
        print("Email error:", e)


# ================= 5-DAY ESCALATION =================
def check_escalation(created_at, status):
    if status != "Pending":
        return False

    created = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")

    days_passed = (datetime.now() - created).days

    if days_passed >= 5:
        return True

    return False