import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Upload de PDF")

# Modelos
class RelatorioUpload(BaseModel):
    status_code: int
    caminho_do_arquivo: str

# Endpoints:
@app.post("/upload")
async def armazena_arquivo(arquivo: UploadFile = File(...)):

    # Validação se o arquivo existe:
    if not arquivo:
        raise HTTPException(status_code=400, detail="Nenhum arquivo foi enviado para upload")

    # Validação se o arquivo é um pdf:
    if arquivo.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="O arquivo enviado não é um PDF")

    # Definindo atual de armazenamento do arquivo
    diretorio = "./uploads"
    os.makedirs(diretorio, exist_ok=True)

    # Salvar o arquivo em um diretório local
    try:
        local_arquivo = os.path.join(diretorio, arquivo.filename)
        arquivo_pdf = await arquivo.read()
        with open(local_arquivo, "wb") as f:
            f.write(arquivo_pdf)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ocorreu um erro ao salvar o arquivo no disco: {e}")

    return RelatorioUpload(
        status_code=200,
        caminho_do_arquivo=local_arquivo
    )

# Configura o FastAPI para servir o arquivo index.html na raiz do projeto
app.mount("/", StaticFiles(directory=".", html=True), name="static")