
import sqlite3
import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE = os.path.join(BASE_DIR, "securelens.db")


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# CREATE DATABASE TABLES
def create_tables():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS user_scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            total_vulnerabilities INTEGER DEFAULT 0,
            summary TEXT,
            vulnerabilities TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    connection.commit()
    connection.close()


# REGISTER USER
def register_user(name, email, password):

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (name, email, password)
            VALUES (?, ?, ?)
            """,
            (name, email, password)
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


# FIND USER
def find_user(email):

    connection = get_connection()

    user = connection.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    connection.close()

    return user


# SAVE USER-SPECIFIC SCAN
def save_user_scan(user_id, filename, vulnerabilities, summary):

    connection = get_connection()

    try:

        connection.execute(
            """
            INSERT INTO user_scans
            (
                user_id,
                filename,
                total_vulnerabilities,
                summary,
                vulnerabilities
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                filename,
                len(vulnerabilities),
                json.dumps(summary),
                json.dumps(vulnerabilities)
            )
        )

        connection.commit()

    finally:
        connection.close()


# GET ONLY THE LOGGED-IN USER'S SCANS
def get_user_scans(user_id):

    connection = get_connection()

    rows = connection.execute(
        """
        SELECT * FROM user_scans
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    ).fetchall()

    connection.close()

    scans = []

    for row in rows:

        scan = dict(row)

        scan["summary"] = json.loads(scan["summary"] or "{}")

        scan["vulnerabilities"] = json.loads(
            scan["vulnerabilities"] or "[]"
        )

        scans.append(scan)

    return scans
