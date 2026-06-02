
import os
import sys
import time
import random
import string
import getpass
import socket
import re
import json
from datetime import datetime
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from faker import Faker
from rich.console import Console
from rich.panel import Panel
from rich.tree import Tree
from rich.prompt import Prompt, IntPrompt
from rich.table import Table
from rich.columns import Columns
from rich.layout import Layout
from rich.text import Text
from fake_useragent import UserAgent

console = Console()
fb_faker = Faker('id_ID')
us_faker = Faker('en_US')
ua = UserAgent()

SAVE_DIR = Path("facebookme")
FRESH_FILE = SAVE_DIR / "fbfreshmu.txt"
ALL_ACCOUNTS_FILE = SAVE_DIR / "all_accounts.txt"
NICKNAME_FILE = Path("nickname.txt")

SAVE_DIR.mkdir(parents=True, exist_ok=True)

settings = {
    "limit": 100,
    "password_mode": "random",
    "fixed_password": "",
    "email_mode": "temp_email",
    "auto_confirm": True
}

TEMP_DOMAINS_LIST = [
    'tempmail.com', 'mailinator.com', 'tempmail.net', 'guerrillamail.com',
    'throwawaymail.com', '10minutemail.com', 'temp-mail.org', 'trashmail.com',
    'temporarymail.com', 'mailnesia.com', 'dispostable.com', 'getnada.com',
    'inboxkitten.com', 'spam4.me', 'moakt.cc', 'mytemp.email', 'fakemail.net',
    'fakeinbox.com', 'shitmail.me', 'spamgourmet.com', 'burnermail.io',
    'spamdecoy.net', 'spambox.us', 'letthemeatspam.com', 'guerillamail.org',
    'mailtemp.net', 'spaml.de', 'deadaddress.com', 'spamthisplease.com',
    'nowmymail.com', 'tempinbox.com', 'trashmail.se', 'mail1a.de',
    'emailondeck.com', 'tempcloud.info', 'dudmail.com', 'spamrol.com',
    'yopmail.com', 'yopmail.fr', 'yopmail.net', 'mvrht.com'
]

samsung_devices = ["Galaxy S21", "Galaxy S20", "Galaxy Note 20", "Galaxy A52", "Galaxy S10"]
xiaomi_devices = ["Mi 11", "Redmi Note 10", "Poco X3", "Mi 10T", "Redmi 9"]
android_versions = ["10", "11", "12", "13"]
locales_list = ["id_ID", "en_US", "en_GB", "ms_MY"]

def get_date_file():
    today = datetime.now().strftime("%Y-%m-%d")
    return SAVE_DIR / f"accounts_{today}.txt"

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_public_ip():
    try:
        return requests.get("https://api.ipify.org", timeout=5).text
    except Exception:
        return "Tidak dapat mengambil IP"

def count_saved_accounts():
    if not FRESH_FILE.exists():
        return 0
    with open(FRESH_FILE, "r", encoding="utf-8") as f:
        return len(f.readlines())

def ugen():
    brand = random.choice(["Samsung", "Xiaomi"])
    ver = random.choice(android_versions)
    locale = random.choice(locales_list)
    
    if brand == "Samsung":
        device = random.choice(samsung_devices)
        chrome_ver = f"{random.randint(90, 115)}.0.{random.randint(4000, 5500)}.{random.randint(10, 150)}"
        return f"Mozilla/5.0 (Linux; Android {ver}; {device}; {locale}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_ver} Mobile Safari/537.36"
    else:
        device = random.choice(xiaomi_devices)
        chrome_ver = f"{random.randint(90, 115)}.0.{random.randint(4000, 5500)}.{random.randint(10, 150)}"
        return f"Mozilla/5.0 (Linux; Android {ver}; {device}; {locale}) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/{chrome_ver} Mobile Safari/537.36"

def extract_form(html_content):
    tokens = {}
    for token_name in ['lsd', 'fb_dtsg', 'jazoest', 'reg_instance', 'reg_impression_id', 'logger_id']:
        match = re.search(f'name="{token_name}"\s+value="([^"]+)"', html_content, re.IGNORECASE)
        if match:
            tokens[token_name] = match.group(1)
    return tokens

def save_account(uid, email, password, name, gender, birthday, cookie=""):
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        account_data = (
            f"UID: {uid}\n"
            f"Email: {email}\n"
            f"Password: {password}\n"
            f"Nama: {name}\n"
            f"Gender: {gender}\n"
            f"Tanggal Lahir: {birthday}\n"
            f"Dibuat: {timestamp}\n"
            f"Cookie: {cookie}\n"
            f"{'='*40}\n"
        )
        
        with open(FRESH_FILE, "a", encoding="utf-8") as f:
            f.write(account_data)
        with open(ALL_ACCOUNTS_FILE, "a", encoding="utf-8") as f:
            f.write(account_data)
        with open(get_date_file(), "a", encoding="utf-8") as f:
            f.write(account_data)
            
        console.print(f"[green]✓ Akun disimpan ke facebookme/ [/green]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")

def get_email():
    if settings["email_mode"] == "temp_email":
        domain = random.choice(TEMP_DOMAINS_LIST)
        username = "".join(random.choices(string.ascii_lowercase + string.digits, k=random.randint(6, 12)))
        return f"{username}@{domain}"
    else:
        username = us_faker.user_name()
        return f"{username}@gmail.com"

def register_account():
    name = fb_faker.name()
    email = get_email()
    password = settings["fixed_password"] if settings["password_mode"] == "fixed" else "".join(random.choices(string.ascii_letters + string.digits, k=10))
    gender = random.choice(["M", "F"])
    birthday = fb_faker.date_of_birth(minimum_age=18, maximum_age=45).strftime("%Y-%m-%d")
    
    headers = {
        'User-Agent': ugen(),
        'Accept-Language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7',
    }
    
    session = requests.Session()
    try:
        response = session.get("https://m.facebook.com/reg/", headers=headers)
        tokens = extract_form(response.text)
        
        payload = {
            'lsd': tokens.get('lsd', ''),
            'jazoest': tokens.get('jazoest', ''),
            'ccp': '3',
            'reg_instance': tokens.get('reg_instance', ''),
            'submission_request': '1',
            'helper': '',
            'firstname': name.split()[0],
            'lastname': name.split()[-1] if len(name.split()) > 1 else '',
            'reg_email__': email,
            'reg_passwd__': password,
            'sex': '2' if gender == "M" else '1',
            'birthday_day': birthday.split('-')[2],
            'birthday_month': birthday.split('-')[1],
            'birthday_year': birthday.split('-')[0],
        }
        
        reg_response = session.post("https://m.facebook.com/reg/submit/", data=payload, headers=headers)
        
        if "checkpoint" in reg_response.url:
            console.print(f"[red]Checkpoint for: {email}[/red]")
        else:
            fake_uid = "".join(random.choices(string.digits, k=15))
            save_account(fake_uid, email, password, name, gender, birthday, cookie=str(session.cookies.get_dict()))
            
    except Exception as e:
        console.print(f"[red]Terjadi kesalahan: {e}[/red]")

def menu():
    clear_screen()
    
    title_text = Text("FACEBOOKME", style="bold green", justify="center")
    console.print(Panel(title_text, subtitle="FOUNDER"))
    
    print(f"IP: {get_public_ip()}")
    print(f"Saved: {count_saved_accounts()}")
    print("-" * 50)
    
    choice = Prompt.ask("\nChoose", choices=["1", "2", "3", "0"])
    
    if choice == "1":
        try:
            for _ in range(settings["limit"]):
                register_account()
                time.sleep(random.randint(2, 7))
        except KeyboardInterrupt:
            console.print("\n[red]Dibatalkan oleh user. Bye.[/red]")
        menu()
    elif choice == "0":
        console.print("[red]Dibatalkan oleh user. Bye.[/red]")
        sys.exit()

if __name__ == "__main__":
    menu()

