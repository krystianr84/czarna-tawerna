"""Hasło strony obsługi - zapisywane tylko jako skrót PBKDF2-SHA256.

Skrót do wklejenia w .streamlit/secrets.toml (albo w Secrets na
Streamlit Community Cloud) tworzy polecenie:

    python -m czarna_tawerna.interfejs.haslo
"""

from __future__ import annotations

import hashlib
import hmac
import secrets

ALGORYTM = "pbkdf2_sha256"
ITERACJE = 600_000


def _digest(haslo: str, sol: bytes, iteracje: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", haslo.encode("utf-8"), sol, iteracje)


def hash_password(haslo: str, sol: bytes | None = None, iteracje: int = ITERACJE) -> str:
    """Skrót hasła z losową solą: pbkdf2_sha256$iteracje$sól$skrót."""
    if not haslo:
        raise ValueError("Hasło nie może być puste")
    sol = sol if sol is not None else secrets.token_bytes(16)
    skrot = _digest(haslo, sol, iteracje)
    return f"{ALGORYTM}${iteracje}${sol.hex()}${skrot.hex()}"


def check_password(haslo: str, zapisany: str) -> bool:
    """Czy hasło pasuje do skrótu; uszkodzony zapis daje False."""
    try:
        algorytm, iteracje, sol, skrot = zapisany.split("$")
        if algorytm != ALGORYTM:
            return False
        wynik = _digest(haslo, bytes.fromhex(sol), int(iteracje))
        return hmac.compare_digest(wynik, bytes.fromhex(skrot))
    except (ValueError, AttributeError):
        return False


if __name__ == "__main__":
    from getpass import getpass

    haslo = getpass("Nowe hasło obsługi: ")
    if haslo != getpass("Powtórz hasło: "):
        raise SystemExit("Hasła się różnią.")
    print("\nWklej do .streamlit/secrets.toml albo do Secrets w Streamlit Cloud:\n")
    print(f'[obsluga]\nhaslo = "{hash_password(haslo)}"')
