import hashlib


def sha256(cleartext: str) -> str:
    """
    Given a string, return its SHA-256 hash
    """
    return hashlib.sha256(cleartext.encode()).hexdigest()
