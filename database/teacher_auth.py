import hashlib
import secrets
import hmac
from getpass import getpass

from database.manage_db import connect


def hash_password(password):

    salt = secrets.token_bytes(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600000
    )

    return salt.hex() + ":" + hashed.hex()


def verify_password(password, stored_hash):

    salt_hex, hashed_hex = stored_hash.split(":")

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt_hex),
        600000
    )

    return hmac.compare_digest(
        hashed.hex(),
        hashed_hex
    )


def authenticate_teacher(username, password):

    with connect() as conn:

        teacher = conn.execute("""
            SELECT *
            FROM teachers
            WHERE username = ?
        """, (username.strip().lower(),)).fetchone()

        if teacher and verify_password(
            password,
            teacher["password_hash"]
        ):

            return {
                "username": teacher["username"],
                "display_name": teacher["display_name"],
                "section_id": teacher["section_id"]
            }

    return None


def create_teachers():

    for section in ["A", "B", "C"]:

        username = f"teacher_{section.lower()}"

        with connect() as conn:

            existing = conn.execute(
                "SELECT username FROM teachers WHERE username = ?",
                (username,)
            ).fetchone()

        if existing:
            print(f"{username} already exists")
            continue

        while True:

            password = getpass(
                f"Set password for {username}: "
            )

            confirm = getpass("Confirm password: ")

            if len(password) < 15:
                print("Use at least 15 characters")

            elif password != confirm:
                print("Passwords do not match")

            else:
                break

        with connect() as conn:

            conn.execute("""
                INSERT INTO teachers
                (username, display_name, password_hash, section_id)
                VALUES (?, ?, ?, ?)
            """, (
                username,
                f"Teacher {section}",
                hash_password(password),
                section
            ))

        print(f"{username} created successfully")


if __name__ == "__main__":
    create_teachers()