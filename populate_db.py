import sqlite3
import random
import base64
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

# AES key (16, 24, or 32 bytes)
KEY = b"thisisasecretkey"  # 16 bytes
DB_NAME = "traffic.db"

# Encryption / Decryption helpers
def encrypt(raw_text: str) -> str:
    """Encrypt text and return base64"""
    data = raw_text.encode("utf-8")
    iv = get_random_bytes(AES.block_size)
    cipher = AES.new(KEY, AES.MODE_CFB, iv)
    encrypted = cipher.encrypt(data)
    return base64.b64encode(iv + encrypted).decode("utf-8")

def decrypt(enc_text: str) -> str:
    """Decrypt base64 text"""
    enc = base64.b64decode(enc_text)
    iv = enc[:AES.block_size]
    cipher = AES.new(KEY, AES.MODE_CFB, iv)
    decrypted = cipher.decrypt(enc[AES.block_size:])
    return decrypted.decode("utf-8")

# Database setup
def create_table():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS traffic")  # clear old records
    cur.execute("""
        CREATE TABLE traffic(
            sno INTEGER PRIMARY KEY AUTOINCREMENT,
            Type TEXT,
            Numberplate TEXT UNIQUE,
            time TEXT,
            Name TEXT,
            phoneno TEXT,
            fine_amount TEXT,
            paymentstatus TEXT,
            token_no INTEGER UNIQUE
        )
    """)
    conn.commit()
    conn.close()

# Insert sample records
def insert_sample_records(n=50):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    types = ["helmet", "overspeeding", "overloading"]
    payment_statuses = ["paid", "unpaid"]

    existing_tokens = set()

    for _ in range(n):
        type_ = random.choice(types)

        # Generate unique token based on type
        while True:
            if type_ == "helmet":
                token = random.randint(0, 9999)
            elif type_ == "overspeeding":
                token = random.randint(10000, 19999)
            else:
                token = random.randint(20000, 29999)
            if token not in existing_tokens:
                existing_tokens.add(token)
                break

        # Encrypt sensitive fields
        num_plate = encrypt(f"TN{random.randint(10,99)}AB{random.randint(1000,9999)}")
        name = encrypt(random.choice(["Arun", "Meena", "Kumar", "Divya", "Ravi", "Priya"]))
        phoneno = encrypt(f"9{random.randint(100000000, 999999999)}")

        violation_time = f"{random.randint(1,28)}/09/2025 {random.randint(0,23)}:{random.randint(0,59)}"
        fine_amount = str(random.choice([500, 1000, 1500]))
        payment_status = random.choice(payment_statuses)

        cur.execute(
            """INSERT INTO traffic 
               (Type, Numberplate, time, Name, phoneno, fine_amount, paymentstatus, token_no) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (type_, num_plate, violation_time, name, phoneno, fine_amount, payment_status, token)
        )

    conn.commit()
    conn.close()
    print(f"✅ Inserted {n} encrypted records into traffic table")

# Run directly
if __name__ == "__main__":
    create_table()
    insert_sample_records(50)
