from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from pydantic import BaseModel

router = APIRouter()

DIRETORIO_DE_UPLOAD = Path(__file__).parent.parent / "uploads"
DIRETORIO_DE_UPLOAD.mkdir(exist_ok=True)

# Modelos:
class RelatorioUpload(BaseModel):
    status_code: int
    caminho_do_arquivo: str


@router.post("/upload")
async def armazena_arquivo(arquivo: UploadFile = File(...)) -> RelatorioUpload:

    # Validação se o arquivo existe:
    if not arquivo:
        raise HTTPException(status_code=400, detail="Nenhum arquivo foi enviado para upload.")

    # Validação se o arquivo é um pdf:
    if arquivo.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="O arquivo enviado não é um PDF.")

    # Salvando o arquivo no diretório 'uploads':
    try:
        caminho_do_arquivo = DIRETORIO_DE_UPLOAD / arquivo.filename
        conteudo = await arquivo.read()
        with open(caminho_do_arquivo, "wb") as f:
            f.write(conteudo)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ocorreu um erro ao salvar o arquivo no disco: {e}")

    return RelatorioUpload(status_code=200, caminho_do_arquivo=str(caminho_do_arquivo))