#!/usr/bin/env python3
"""Šifrování dat KPI vysvědčení.

  python3 nastroje/sifra.py zasifrovat   # soukrome/data.json -> data.enc
  python3 nastroje/sifra.py rozsifrovat  # data.enc -> soukrome/data.json

Heslo se čte z proměnné KPI_HESLO, jinak ze souboru ~/kpi-vysvedceni-heslo.txt.
Formát: PBKDF2-SHA256 (310 000 iterací) + AES-256-GCM, stejně jako v prohlížeči.
"""
import base64, json, os, secrets, sys, hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = Path(__file__).resolve().parent.parent
PLAIN = ROOT / "soukrome" / "data.json"
ENC = ROOT / "data.enc"
IT = 310_000


def heslo():
    pw = os.environ.get("KPI_HESLO")
    if not pw:
        pw = (Path.home() / "kpi-vysvedceni-heslo.txt").read_text().strip()
    return pw


def key(pw, salt, it):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, it, 32)


def zasifrovat():
    data = json.loads(PLAIN.read_text())  # ověří, že je to platný JSON
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
    salt, iv = secrets.token_bytes(16), secrets.token_bytes(12)
    ct = AESGCM(key(heslo(), salt, IT)).encrypt(iv, raw, None)
    b = lambda x: base64.b64encode(x).decode()
    ENC.write_text(json.dumps({"v": 1, "it": IT, "salt": b(salt), "iv": b(iv), "ct": b(ct)}))
    print(f"Zašifrováno: {ENC} ({len(raw)} B dat)")


def rozsifrovat():
    e = json.loads(ENC.read_text())
    d = lambda x: base64.b64decode(x)
    raw = AESGCM(key(heslo(), d(e["salt"]), e["it"])).decrypt(d(e["iv"]), d(e["ct"]), None)
    PLAIN.parent.mkdir(exist_ok=True)
    PLAIN.write_text(json.dumps(json.loads(raw), ensure_ascii=False, indent=2) + "\n")
    print(f"Rozšifrováno: {PLAIN}")


if __name__ == "__main__":
    {"zasifrovat": zasifrovat, "rozsifrovat": rozsifrovat}.get(
        sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
