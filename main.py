from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from routers import upload, arquivos

app = FastAPI(title="Upload de PDF")

# Inclusão dos endpoints:
app.include_router(upload.router)
app.include_router(arquivos.router)

# Configura o FastAPI para servir o arquivo index.html na raiz do projeto
app.mount("/", StaticFiles(directory=".", html=True), name="static")