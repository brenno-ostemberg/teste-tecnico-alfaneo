import re
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse, FileResponse
from pathlib import Path

router = APIRouter()

DIRETORIO_DE_UPLOAD = Path(__file__).parent.parent / "uploads"
TAMANHO_LOTE = 1024 * 64


# Funções auxiliares:

def _buscar_arquivo_por_nome(nome_arquivo: str) -> Path:
    caminho_do_arquivo = DIRETORIO_DE_UPLOAD / nome_arquivo
    if not caminho_do_arquivo.exists():
        raise HTTPException(status_code=404, detail="Arquivo não encontrado.")
    return caminho_do_arquivo


def _parsear_range(range_header: str, tamanho_total: int) -> tuple[int, int]:
    match = re.fullmatch(r"bytes=(\d+)-(\d+)", range_header.strip())

    if not match:
        raise HTTPException(status_code=400, detail="Formato inválido do header 'Range'.")

    inicio = int(match.group(1))
    fim    = int(match.group(2))

    if inicio > fim or fim >= tamanho_total:
        raise HTTPException(
            status_code=416,
            detail=f"Range solicitado excede o tamanho total do arquivo. Tamanho: {tamanho_total} bytes.",
            headers={"Content-Range": f"bytes */{tamanho_total}"},
        )

    return inicio, fim


def _iterar_arquivo_pdf(caminho_do_arquivo: Path, inicio: int, fim: int):
    with open(caminho_do_arquivo, "rb") as arquivo_pdf:
        arquivo_pdf.seek(inicio)
        restante = fim - inicio + 1
        while restante > 0:
            tamanho_leitura = min(restante, TAMANHO_LOTE)
            pedaco = arquivo_pdf.read(tamanho_leitura)
            if not pedaco:
                break
            yield pedaco
            restante -= tamanho_leitura


@router.get("/arquivos/{nome_arquivo}")
def ler_arquivo_pdf(nome_arquivo: str, request: Request):
    # Passo 2: Verifica existência do arquivo
    caminho_do_arquivo = _buscar_arquivo_por_nome(nome_arquivo)

    # Passo 3: Obtem tamanho total do arquivo (Use no Content-Range)
    tamanho_total      = caminho_do_arquivo.stat().st_size

    # Passo 4: Lê o header Range
    range_header       = request.headers.get("Range")

    # Passo 5: Se não existir range, retorna arquivo inteiro
    if not range_header:
        return FileResponse(
            caminho_do_arquivo,
            media_type="application/pdf",
            headers={"Accept-Ranges": "bytes"},
        )

    # Passo 6: Parse e validação do range
    inicio, fim       = _parsear_range(range_header, tamanho_total)

    # Passo 7: Tamanho do pedaço do pdf que será retornado:
    tamanho_do_pedaco = fim - inicio + 1

    # Passo 8: Monta os headers obrigatórios
    headers = {
        "Content-Range":  f"bytes {inicio}-{fim}/{tamanho_total}",
        "Content-Length": str(tamanho_do_pedaco),
        "Accept-Ranges":  "bytes",
    }

    # Passo 9: Retorna StreamingResponse com o pedaço do arquivo e Status 206
    return StreamingResponse(
        _iterar_arquivo_pdf(caminho_do_arquivo, inicio, fim),
        media_type="application/pdf",
        headers=headers,
        status_code=206,
    )