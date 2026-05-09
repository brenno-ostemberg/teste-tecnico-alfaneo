import io
import pytest
from fastapi.testclient import TestClient
from main import app

# PDF mínimo válido: usado como dado base em todos os testes
# Estrutura real de PDF para não depender de arquivo externo

PDF_MINIMO = (
    b"%PDF-1.4\n"
    b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >>\nendobj\n"
    b"xref\n0 4\n"
    b"trailer\n<< /Size 4 /Root 1 0 R >>\n"
    b"startxref\n0\n%%EOF"
)


@pytest.fixture(scope="session")
def http_client():
    """Cliente HTTP compartilhado por toda a sessão de testes."""
    return TestClient(app)


@pytest.fixture
def pdf_no_servidor(http_client):
    """
    Faz upload de um PDF e retorna o nome do arquivo salvo.
    Garante que o arquivo existe no servidor antes dos testes de GET.
    """
    resposta = http_client.post(
        "/upload",
        files={"arquivo": ("fixture.pdf", io.BytesIO(PDF_MINIMO), "application/pdf")},
    )
    assert resposta.status_code == 200, (
        f"Setup falhou: upload retornou {resposta.status_code} — {resposta.json()}"
    )
    return "fixture.pdf"