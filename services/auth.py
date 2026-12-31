"""Small email/password authentication helpers for Echo."""

import hashlib
import hmac
import re
import secrets

from services.storage import create_user, get_user_by_email

_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def _hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), 310_000)
    return f"\u007b salt \u007d$\u007b digest.hex() \u007d"


def _verify_password(password, stored_hash):
    try:
        salt, expected = stored_hash.split("$", 1)
        actual = _hash_password(password, salt).split("$", 1)[1]
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def sign_up(email, password):
    email = (email or "").strip().lower()
    if not _EMAIL_RE.match(email):
        raise ValueError("Enter a valid email address.")
    if len(password or "") < 8:
        raise ValueError("Your password must be at least 8 characters.")
    if len(password) > 256:
        raise ValueError("Your password is too long.")
    if get_user_by_email(email):
        raise ValueError("An account with this email already exists. Please log in.")
    try:
        return create_user(email, _hash_password(password))
    except Exception:
        if get_user_by_email(email):
            raise ValueError("An account with this email already exists. Please log in.") from None
        raise


def log_in(email, password):
    email = (email or "").strip().lower()
    user = get_user_by_email(email)
    if not user or not _verify_password(password or "", user["password_hash"]):
        raise ValueError("The email or password is incorrect.")
    return {"id": user["id"], "email": user["email"]}
