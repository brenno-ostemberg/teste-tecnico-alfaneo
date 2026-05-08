import os
from fastapi import FastAPI, UploadFile, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Upload de PDF")

# Definindo atual de armazenamento do arquivo
diretorio = "/"

# Modelos
class RelatorioUpload(BaseModel):
    status_code: int
    caminho_do_arquivo: str

# Endpoints:
@app.post("/upload")
def armazena_arquivo(arquivo: UploadFile):

    # Validação do arquivo:
    if not arquivo:
        raise HTTPException(status_code=400, detail="Nenhum arquivo foi enviado para upload")

    # Salvar o arquivo em um diretório local
    try:
        local_arquivo = os.path.join(diretorio, arquivo.filename)
        with open(local_arquivo, "w") as f:
            f.write(arquivo.read())
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ocorreu um erro ao salvar o arquivo no disco: {e}")

    return RelatorioUpload(
        status_code=200,
        caminho_do_arquivo=f"{local_arquivo}" + f"{arquivo.filename}"
    )
