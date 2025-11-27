import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
import random






mails_found = [line.strip() for line in open('mails_found.txt')]
print(f'mails_found: {len(mails_found)}')

mails_unique = list(dict.fromkeys(mails_found))
print(f'mails_unique: {len(mails_unique)}')


mails_sent = []
try:
    mails_sent = [line.strip() for line in open('mails_sent.txt')]
except Exception as e:
    print(f'no mails_sent.txt')

print(f'mails_sent: {len(mails_sent)}')


mails_arr = [m for m in mails_unique if not m in mails_sent]
print(f'mails_arr: {len(mails_arr)}')


print(f'connecting to SMTP ...')


server = smtplib.SMTP("mail.privateemail.com", 587)
server.starttls()
server.login('info@0rbt.com', 'zkuR4#kmP')
print(f'connected!')

f_mails_sent = open('mails_sent.txt','a+')
f_mails_not_sent = open('mails_not_sent.txt','a+')

mail_title = f'Bewerbung?!'
mail_text = """
Guten Tag,

interessantes Unternehmen daher möchte ich mich erkundigen ob Sie aktuell offene Stellen im Bereich der Softwareentwicklung haben oder zukünftig eine Verstärkung ihres Teams planen.

Falls ja, finden Sie ein paar Projekte von mir auf meiner Seite. Ich programmiere seit 5 Jahren, größtenteils in Python und Javascript.

Bei Interesse einfach melden.

seize the day!
"""
for m in mails_arr:
    print(f'sending to {m}')
    try:
        message = MIMEMultipart()
        message["From"] = 'info@0rbt.com'
        message["To"] = f'{m}'
        message["Subject"] = mail_title
        message.attach(MIMEText(mail_text, "plain"))
        server.sendmail('info@0rbt.com', f'{m}', message.as_string())
        print("✅ Email sent successfully!")
        f_mails_sent.write(f'{m}\n')
        f_mails_sent.flush()
    except Exception as e:
        print(f"❌ Error: {e}")
        f_mails_not_sent.write(f'{m}\n')
        f_mails_not_sent.flush()

    time.sleep(random.randint(24,48))

f_mails_sent.close()
f_mails_not_sent.close()

print(f'logging out ...')
server.quit()
print(f'finished!')