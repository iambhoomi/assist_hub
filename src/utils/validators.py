import re


def clean_name(v: str) -> str:
    v = " ".join(v.split())
    letters = sum(c.isalpha() for c in v)
    if letters < 2 or len(v) > 100 or not all(c.isalpha() or c in " .'-" for c in v):
        raise ValueError("Enter your full name using letters only (no numbers or symbols)")
    return v


def clean_phone(v: str | None) -> str | None:
    v = (v or "").strip()
    if not v:
        return None
    digits = re.sub(r"\D", "", v)
    if not re.fullmatch(r"\+?[\d\s\-()]+", v) or not 7 <= len(digits) <= 15:
        raise ValueError("Enter a valid phone number, for example +91 98765 43210")
    return v


def clean_label(v: str | None, what: str, max_len: int = 40) -> str | None:
    v = " ".join((v or "").split())
    if not v:
        return None
    if len(v) < 2 or len(v) > max_len or not re.fullmatch(r"[A-Za-z0-9 &/\-]+", v):
        raise ValueError(f"{what} must be 2 to {max_len} characters: letters, numbers, spaces, & / -")
    return v


def check_password(v: str) -> str:
    if not re.search(r"[A-Z]", v):
        raise ValueError("Password needs at least one uppercase letter")
    if not re.search(r"[a-z]", v):
        raise ValueError("Password needs at least one lowercase letter")
    if not re.search(r"[0-9]", v):
        raise ValueError("Password needs at least one number")
    return v


def clean_category(v: str | None, what: str = "Category", max_len: int = 40) -> str | None:
    """Letters only (spaces, & / - allowed), so "123" can't become a category."""
    v = " ".join((v or "").split())
    if not v:
        return None
    if len(v) < 2 or len(v) > max_len or not re.fullmatch(r"[A-Za-z][A-Za-z &/\-]*", v):
        raise ValueError(f"{what} must be 2 to {max_len} letters. Spaces, & / - are fine, numbers are not")
    return v