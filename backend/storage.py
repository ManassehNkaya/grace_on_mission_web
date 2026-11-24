"""Parameterized persistence for PostgreSQL; SQLite is an explicit local test fallback."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from uuid import uuid4


class Store:
    def __init__(self, url):
        self.url = url
        self.sqlite = url.startswith('sqlite:///')
        if not self.sqlite and not url.startswith(('postgresql://', 'postgres://')):
            raise ValueError('DATABASE_URL must be PostgreSQL or an explicit SQLite URL')

    @contextmanager
    def connect(self):
        if self.sqlite:
            conn = sqlite3.connect(self.url.removeprefix('sqlite:///'), timeout=10)
        else:
            import psycopg
            conn = psycopg.connect(self.url, connect_timeout=5)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        with self.connect() as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS contacts (
                id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL,
                topic TEXT NOT NULL CHECK (topic IN ('general','prayer','collection')),
                message TEXT NOT NULL, consent_at TEXT NOT NULL, created_at TEXT NOT NULL
            )''')
            conn.execute('CREATE INDEX IF NOT EXISTS contacts_created_at ON contacts(created_at)')

    def ping(self):
        with self.connect() as conn:
            conn.execute('SELECT 1').fetchone()

    def add_contact(self, name, email, topic, message):
        now = datetime.now(timezone.utc).isoformat()
        marks = ','.join(['?' if self.sqlite else '%s'] * 7)
        with self.connect() as conn:
            conn.execute(f'INSERT INTO contacts (id,name,email,topic,message,consent_at,created_at) VALUES ({marks})',
                         (str(uuid4()), name, email, topic, message, now, now))
