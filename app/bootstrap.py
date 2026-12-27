"""Create a starter admin from env vars on first boot (hosting / deploys)."""
import os

from app.extensions import db
from app.models import User


def is_weak_password(password: str) -> bool:
    """Same rule as the sign-up form: 10+ characters from at least 3 character types."""
    types = sum([
        any(c.islower() for c in password),
        any(c.isupper() for c in password),
        any(c.isdigit() for c in password),
        any(not c.isalnum() for c in password),
    ])
    return len(password) < 10 or types < 3


def ensure_bootstrap_admin() -> None:
    email = (os.environ.get("BOOTSTRAP_ADMIN_EMAIL") or os.environ.get("ADMIN_EMAIL") or "").strip()
    password = (os.environ.get("BOOTSTRAP_ADMIN_PASSWORD") or os.environ.get("ADMIN_PASSWORD") or "").strip()
    name = (os.environ.get("BOOTSTRAP_ADMIN_NAME") or "Admin").strip() or "Admin"
    if not email or not password:
        return
    existing = User.query.filter_by(email=email.lower()).first()
    if existing:
        return
    if is_weak_password(password):
        raise RuntimeError(
            "BOOTSTRAP_ADMIN_PASSWORD is too weak. Use at least 10 characters "
            "with a mix of upper/lowercase letters, numbers, and symbols."
        )
    user = User(name=name, email=email.lower(), is_admin=True)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
