import re
from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from pydantic import BaseModel

app = FastAPI(title="Upload de PDF")

DIRETORIO_DE_UPLOAD = Path(__file__).parent / "uploads"
DIRETORIO_DE_UPLOAD.mkdir(exist_ok=True)

TAMANHO_LOTE = 1024 * 64

# Modelos
class RelatorioUpload(BaseModel):
    status_code: int
    caminho_do_arquivo: str

# Funções auxiliares:

def _buscar_arquivo_por_nome(nome_arquivo: str) -> Path:
    caminho_do_arquivo = DIRETORIO_DE_UPLOAD / nome_arquivo
    if not caminho_do_arquivo.exists():
        raise HTTPException(status_code=404, detail="Arquivo não encontrado")
    return caminho_do_arquivo

def _parsear_range(range_header: str, tamanho_total: int) -> tuple[int, int]:
    match = re.fullmatch(r"bytes=(\d+)-(\d+)", range_header.strip())
    
    if not match:
        raise HTTPException(status_code=400, detail="Formato inválido do header 'Range'")
    
    inicio = int(match.group(1))
    fim = int(match.group(2))
    
    if inicio > fim or fim >= tamanho_total:
        raise HTTPException(
            status_code=416, 
            detail=f"Range solicitado excede o tamanho total do arquivo. Tamanho do arquivo: {tamanho_total} bytes.",
            headers={"Content-Range": f"bytes */{tamanho_total}"}
            )
    
    return inicio, fim

def _iterar_arquivo_pdf(caminho_do_arquivo: Path, inicio: int, fim: int):
    with open(caminho_do_arquivo, "rb") as arquivo_pdf:
        arquivo_pdf.seek(inicio)
        restante = fim - inicio + 1
        while restante > 0:
            tamanho_leitura = min(restante, TAMANHO_LOTE)
            pedacos_pdf = arquivo_pdf.read(tamanho_leitura)
            if not pedacos_pdf:
                break
            yield pedacos_pdf
            restante -= tamanho_leitura

# Endpoints:
@app.post("/upload")
async def armazena_arquivo(arquivo: UploadFile = File(...)):

    # Validação se o arquivo existe:
    if not arquivo:
        raise HTTPException(status_code=400, detail="Nenhum arquivo foi enviado para upload")

    # Validação se o arquivo é um pdf:
    if arquivo.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="O arquivo enviado não é um PDF")

    # Salvar o arquivo em um diretório local
    try:
        caminho_do_arquivo = DIRETORIO_DE_UPLOAD / arquivo.filename
        arquivo_pdf = await arquivo.read()
        with open(caminho_do_arquivo, "wb") as f:
            f.write(arquivo_pdf)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ocorreu um erro ao salvar o arquivo no disco: {e}")

    return RelatorioUpload(
        status_code=200,
        caminho_do_arquivo=str(caminho_do_arquivo)
    )

@app.get("/arquivos/{nome_arquivo}")
def ler_arquivo_pdf(nome_arquivo: str, request: Request):
    # Passo 2: Verifica existência do arquivo
    caminho_do_arquivo = _buscar_arquivo_por_nome(nome_arquivo)

    # Passo 3: Obtem tamanho total do arquivo (Use no Content-Range)
    tamanho_total = caminho_do_arquivo.stat().st_size
    
    # Passo 4: Lê o header Range
    range_header = request.headers.get("Range")

    # Passo 5: Se não existir range, retorna arquivo inteiro
    if not range_header:
        return FileResponse(
            caminho_do_arquivo,
            media_type="application/pdf",
            headers={"Accept-Ranges": "bytes"}
        )

    # Passo 6: Parse e validação do range
    inicio, fim = _parsear_range(range_header, tamanho_total)

    # Passo 7: Tamanho do pedaço do pdf que será retornado:
    tamanho_do_pedaco = fim - inicio + 1

    # Passo 8: Monta os headers obrigatórios
    headers = {
        "Content-Range": f"bytes {inicio}-{fim}/{tamanho_total}",
        "Content-Length": str(tamanho_do_pedaco),
        "Content-Type": "application/pdf",
        "Accept-Ranges": "bytes"
    }

    # Passo 9: Retorna StreamingResponse com o pedaço do arquivo e Status 206
    return StreamingResponse(
        _iterar_arquivo_pdf(caminho_do_arquivo, inicio, fim),
        media_type="application/pdf",
        headers=headers,
        status_code=206
    )

# Configura o FastAPI para servir o arquivo index.html na raiz do projeto
app.mount("/", StaticFiles(directory=".", html=True), name="static")