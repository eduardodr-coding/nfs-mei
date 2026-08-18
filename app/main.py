from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import clientes, dashboard, notas, servicos
from app.scheduler import iniciar_scheduler, parar_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    iniciar_scheduler()
    yield
    parar_scheduler()


app = FastAPI(title="Caderneta — Assistente de NFS-e para MEI", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(clientes.router)
app.include_router(servicos.router)
app.include_router(notas.router)
app.include_router(dashboard.router)


@app.get("/health")
def health():
    return {"status": "ok"}
