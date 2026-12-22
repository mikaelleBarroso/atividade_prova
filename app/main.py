from fastapi import FastAPI

from app.routers import auth, tarefas, usuarios

app = FastAPI()

app.include_router(usuarios.router)
app.include_router(auth.router)
app.include_router(tarefas.router)
