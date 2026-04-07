# db_util.py
import sqlite3
import base64
import os
from Crypto.Cipher import AES

DB_NAME = "traffic.db"
# KEY must be the same as populate_db.py. For production use env var.
KEY = os.environ.get("AES_KEY", "thisisasecretkey").encode()  # must be exactly 16/24/32 bytes

def decrypt(enc_text: str) -> str:
    """Try to decrypt a base64 value; if fails, return original."""
    try:
        enc = base64.b64decode(enc_text)
        iv = enc[:AES.block_size]
        cipher = AES.new(KEY, AES.MODE_CFB, iv)
        decrypted = cipher.decrypt(enc[AES.block_size:])
        return decrypted.decode("utf-8")
    except Exception:
        return enc_text

def fetch_all_records():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(
        "SELECT sno, Type, Numberplate, time, Name, phoneno, fine_amount, paymentstatus, token_no FROM traffic"
    )
    rows = cur.fetchall()
    conn.close()

    records = []
    for r in rows:
        records.append({
            "sno": r["sno"],
            "Type": r["Type"],
            "Numberplate": decrypt(r["Numberplate"]),
            "time": r["time"],
            "Name": decrypt(r["Name"]),
            "phoneno": decrypt(r["phoneno"]),
            "fine_amount": r["fine_amount"],
            "paymentstatus": r["paymentstatus"],
            "token_no": r["token_no"],
        })
    return records

# Quick test
if __name__ == "__main__":
    for rec in fetch_all_records()[:5]:
        print(rec)
