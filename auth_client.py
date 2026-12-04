import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()


def new_client():
    """A separate client for every user session. A shared client would mix up sessions between users."""
    return create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))


def _friendly(e):
    msg = str(e).lower()
    if "already registered" in msg or "already been registered" in msg:
        return "This email is already registered. Please log in."
    if "invalid login" in msg:
        return "Incorrect email or password."
    if "password" in msg and ("weak" in msg or "at least" in msg or "should" in msg):
        return "Password is too weak (use at least 8 characters with letters and digits)."
    if "rate limit" in msg:
        return "Too many attempts. Please try again later."
    if "invalid" in msg and "email" in msg:
        return "Please enter a valid email address."
    return "Something went wrong: " + str(e)[:100]


def sign_up(email, password):
    """Returns (ok, message, client)"""
    client = new_client()
    try:
        res = client.auth.sign_up({"email": email, "password": password})
        if res.session is None:
            return False, "Account created, but you need to confirm your email.", client
        return True, "Account created!", client
    except Exception as e:
        return False, _friendly(e), client


def sign_in(email, password):
    """Returns (ok, message, client)"""
    client = new_client()
    try:
        client.auth.sign_in_with_password({"email": email, "password": password})
        return True, "Logged in!", client
    except Exception as e:
        return False, _friendly(e), client


def sign_out(client):
    try:
        client.auth.sign_out()
    except Exception:
        pass


def send_reset_code(email):
    """Sends a 6-digit reset code to the email. Returns (ok, message). Does not reveal whether the email exists."""
    client = new_client()
    try:
        client.auth.reset_password_for_email(email)
        return True, "If this email is registered, a 6-digit code has been sent. Check your inbox and spam folder."
    except Exception as e:
        return False, _friendly(e)


def reset_password_with_code(email, code, new_password):
    """Checks the code, sets the new password and signs out. Returns (ok, message)."""
    client = new_client()
    try:
        client.auth.verify_otp({"email": email, "token": code, "type": "recovery"})
    except Exception as e:
        if "rate limit" in str(e).lower():
            return False, _friendly(e)
        return False, "The code is wrong or has expired. Please request a new code."
    try:
        client.auth.update_user({"password": new_password})
    except Exception as e:
        if "different from the old" in str(e).lower():
            return False, "Please choose a password that is different from your old one."
        return False, _friendly(e)
    try:
        client.auth.sign_out()
    except Exception:
        pass
    return True, "Password updated. You can log in now."
