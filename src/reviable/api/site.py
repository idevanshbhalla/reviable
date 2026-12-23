from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from reviable.api.app import app, get_engine


@asynccontextmanager
async def prepare_database(site: FastAPI) -> AsyncIterator[None]:
    """Create any missing tables before the first visitor arrives."""
    get_engine()
    yield


site = FastAPI(lifespan=prepare_database, docs_url=None, openapi_url=None)
site.mount("/api", app)
site.mount("/", StaticFiles(directory="web/dist", html=True))