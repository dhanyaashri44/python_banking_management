import hashlib
import hmac
import os
from decimal import Decimal, InvalidOperation


class BankError(Exception):
    pass


def to_paise(text):
    try:
        value = Decimal(str(text).strip())
        if not value.is_finite() or value <= 0 or value > 10**9 or value != round(value, 2):
            raise BankError("Enter a positive amount with up to 2 decimals.")
    except InvalidOperation:
        raise BankError("Invalid amount.")
    return int(value * 100)


def _hash(pin, salt):
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), salt, 100_000)


class Bank:
    def __init__(self, conn):
        self.conn = conn

    def create_account(self, name, pin):
        name = name.strip()
        if not name:
            raise BankError("Name is required.")
        if not (len(pin) == 4 and pin.isdigit()):
            raise BankError("PIN must be exactly 4 digits.")
        salt = os.urandom(16)
        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO accounts (name, salt, pin) VALUES (?, ?, ?)",
                (name, salt, _hash(pin, salt)))
        return cur.lastrowid

    def login(self, acc_no, pin):
        row = self.conn.execute(
            "SELECT salt, pin FROM accounts WHERE acc_no = ?", (acc_no,)).fetchone()
        if not row or not hmac.compare_digest(_hash(pin, row[0]), row[1]):
            raise BankError("Wrong account number or PIN.")

    def balance(self, acc_no):
        row = self.conn.execute(
            "SELECT balance FROM accounts WHERE acc_no = ?", (acc_no,)).fetchone()
        if not row:
            raise BankError("Account not found.")
        return row[0]

    def _change(self, acc_no, delta, kind):
        new = self.balance(acc_no) + delta
        if new < 0:
            raise BankError("Insufficient balance.")
        self.conn.execute("UPDATE accounts SET balance = ? WHERE acc_no = ?", (new, acc_no))
        self.conn.execute(
            "INSERT INTO transactions (acc_no, type, amount, balance) VALUES (?, ?, ?, ?)",
            (acc_no, kind, abs(delta), new))

    def deposit(self, acc_no, amount):
        with self.conn:
            self._change(acc_no, to_paise(amount), "Deposit")

    def withdraw(self, acc_no, amount):
        with self.conn:
            self._change(acc_no, -to_paise(amount), "Withdraw")

    def transfer(self, source, target, amount):
        if source == target:
            raise BankError("Cannot transfer to the same account.")
        paise = to_paise(amount)
        with self.conn:  # both sides succeed, or neither does
            self._change(source, -paise, "Transfer out")
            self._change(target, paise, "Transfer in")

    def history(self, acc_no, limit=10):
        return self.conn.execute(
            "SELECT created, type, amount, balance FROM transactions "
            "WHERE acc_no = ? ORDER BY id DESC LIMIT ?", (acc_no, limit)).fetchall()
