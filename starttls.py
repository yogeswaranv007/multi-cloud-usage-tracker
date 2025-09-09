import smtplib
u="thejasbit@gmail.com"; p="ulyesulqoufgjtbx"
s=smtplib.SMTP("smtp.gmail.com",587,timeout=20); s.ehlo(); s.starttls(); s.ehlo(); s.login(u,p); print("587 OK"); s.quit()