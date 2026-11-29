import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
app=FastAPI(title="Enterprise AI Knowledge & Support Platform",version="1.0.0",description="Document-grounded enterprise knowledge assistant")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:8501","http://127.0.0.1:8501"],allow_methods=["*"],allow_headers=["*"])
app.include_router(router)
