"""Grace on Mission application tier. Never exposes submitted messages publicly."""
import os
import re
import time
from ipaddress import ip_address
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from threading import Lock
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, field_validator

from storage import Store


class Contact(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    topic: Literal['general', 'prayer', 'collection'] = 'general'
    message: str = Field(min_length=10, max_length=5000)
    consent: bool
    website: str = Field(default='', max_length=200)

    @field_validator('email')
    @classmethod
    def email_format(cls, value):
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', value):
            raise ValueError('Enter a valid email address')
        return value.lower()

    @field_validator('consent')
    @classmethod
    def consent_required(cls, value):
        if value is not True:
            raise ValueError('Consent is required')
        return value


class RateLimit:
    """Single-worker limiter. Nginx provides the public-facing limit as well."""
    def __init__(self):
        self.entries = defaultdict(deque)
        self.lock = Lock()

    def allow(self, key):
        now = time.monotonic()
        with self.lock:
            for old in list(self.entries):
                while self.entries[old] and self.entries[old][0] < now - 600:
                    self.entries[old].popleft()
                if not self.entries[old]:
                    del self.entries[old]
            hits = self.entries[key]
            if len(hits) >= 5:
                return False
            hits.append(now)
            return True


def create_app(database_url=None):
    store = Store(database_url or os.environ.get('DATABASE_URL', 'sqlite:///./grace-local.db'))
    limiter = RateLimit()
    origin = os.environ.get('PUBLIC_ORIGIN', 'http://localhost:8080').rstrip('/')
    trust_proxy = os.environ.get('TRUST_PROXY', 'false').lower() == 'true'

    @asynccontextmanager
    async def lifespan(app):
        store.initialize()
        yield

    app = FastAPI(title='Grace on Mission API', version='1.0.0', lifespan=lifespan,
                  docs_url=None, redoc_url=None, openapi_url=None)

    @app.middleware('http')
    async def boundaries(request: Request, call_next):
        if request.method == 'POST':
            # Protect browser submissions. Clients without Origin are subject to limits.
            incoming = request.headers.get('origin')
            if incoming and incoming.rstrip('/') != origin:
                from fastapi.responses import JSONResponse
                return JSONResponse({'detail':'Origin not allowed'}, status_code=403)
            if request.headers.get('content-type', '').split(';')[0] != 'application/json':
                from fastapi.responses import JSONResponse
                return JSONResponse({'detail':'JSON required'}, status_code=415)
            if request.headers.get('content-length', '').isdigit() and int(request.headers['content-length']) > 32768:
                from fastapi.responses import JSONResponse
                return JSONResponse({'detail':'Request too large'}, status_code=413)
        response = await call_next(request)
        response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        return response

    @app.get('/api/health')
    def health():
        try:
            store.ping()
        except Exception:
            raise HTTPException(503, 'Database unavailable') from None
        return {'status':'ok'}

    @app.post('/api/contact', status_code=201)
    def contact(data: Contact, request: Request):
        if data.website:
            return {'status':'received'}
        key = request.client.host if request.client else 'unknown'
        if trust_proxy:
            # Enable only behind the private Nginx hop, which overwrites this header.
            forwarded = request.headers.get('x-forwarded-for', '')
            try:
                key = str(ip_address(forwarded))
            except ValueError:
                pass
        if not limiter.allow(key):
            raise HTTPException(429, 'Please wait before sending again', headers={'Retry-After':'600'})
        try:
            store.add_contact(data.name, data.email, data.topic, data.message)
        except Exception:
            raise HTTPException(503, 'Message storage unavailable; please try again later') from None
        return {'status':'received'}

    return app


app = create_app()
