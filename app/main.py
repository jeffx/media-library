from __future__ import annotations
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .routers import items, copies, lookup
from . import web

app = FastAPI(title='Media Inventory API', version='0.1.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

@app.get('/', tags=['meta'])
def root():
    return {'name': 'media-inventory', 'status': 'ok'}

@app.get('/health', tags=['meta'])
def health():
    return {'ok': True}

app.include_router(lookup.router)
app.include_router(items.router)
app.include_router(copies.router)
app.include_router(web.router)

app.mount("/static", StaticFiles(directory="static"), name="static")
