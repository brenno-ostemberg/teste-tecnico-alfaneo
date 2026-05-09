import io
from conftest import PDF_MINIMO

class TestPostUpload:

    def test_upload_pdf_valido_retorna_200_e_caminho(self, http_client):
        """
        Caso de Teste 01: Upload de PDF válido
        - Dado: um arquivo PDF válido
        - Quando: POST /upload com o arquivo
        - Então: status 200 e corpo com caminho_do_arquivo
        """
        arquivo = io.BytesIO(PDF_MINIMO)

        resposta = http_client.post(
            "/upload",
            files={"arquivo": ("teste.pdf", arquivo, "application/pdf")},
        )

        assert resposta.status_code == 200
        assert "caminho_do_arquivo" in resposta.json()
        assert resposta.json()["caminho_do_arquivo"].endswith("teste.pdf")

    def test_upload_sem_arquivo_retorna_422(self, http_client):
        """
        Caso de Teste 02: Upload sem arquivo
        - Dado: requisição sem campo de arquivo
        - Quando: POST /upload sem multipart
        - Então: status 422 (FastAPI rejeita antes de chegar no endpoint)
        """
        resposta = http_client.post("/upload")

        assert resposta.status_code == 422

    def test_upload_arquivo_txt_retorna_400(self, http_client):
        """
        Caso de Teste 03: Upload de arquivo .txt
        - Dado: um arquivo de texto simples
        - Quando: POST /upload com content_type text/plain
        - Então: status 400 com mensagem de erro
        """
        arquivo = io.BytesIO(b"conteudo qualquer")

        resposta = http_client.post(
            "/upload",
            files={"arquivo": ("documento.txt", arquivo, "text/plain")},
        )

        assert resposta.status_code == 400
        assert "não é um PDF" in resposta.json()["detail"]

    def test_upload_com_content_type_adulterado_retorna_400(self, http_client):
        """
        Caso de Teste 04: Upload com content_type adulterado
        - Dado: um arquivo PNG enviado com content_type image/png
        - Quando: POST /upload
        - Então: status 400
        """
        arquivo = io.BytesIO(b"\x89PNG\r\n\x1a\n")

        resposta = http_client.post(
            "/upload",
            files={"arquivo": ("imagem.png", arquivo, "image/png")},
        )

        assert resposta.status_code == 400
        assert "não é um PDF" in resposta.json()["detail"]

class TestGetArquivos:

    def test_arquivo_inexistente_retorna_404(self, http_client):
        """
        Caso de Teste 05: Arquivo não encontrado
        - Dado: nome de arquivo que não existe no servidor
        - Quando: GET /arquivos/nao_existe.pdf
        - Então: status 404
        """
        resposta = http_client.get("/arquivos/nao_existe.pdf")

        assert resposta.status_code == 404
        assert "não encontrado" in resposta.json()["detail"].lower()

    def test_sem_header_range_retorna_arquivo_completo(self, http_client, pdf_no_servidor):
        """
        Caso de Teste 06: Requisição sem header Range
        - Dado: arquivo PDF existente no servidor
        - Quando: GET /arquivos/{nome} sem header Range
        - Então: status 200, conteúdo completo e header Accept-Ranges presente
        """
        resposta = http_client.get(f"/arquivos/{pdf_no_servidor}")

        assert resposta.status_code == 200
        assert resposta.content == PDF_MINIMO
        assert resposta.headers["accept-ranges"] == "bytes"

    def test_range_valido_retorna_206_e_headers_corretos(self, http_client, pdf_no_servidor):
        """
        Caso de Teste 07: Range válido — verificação dos headers
        - Dado: arquivo PDF existente no servidor
        - Quando: GET /arquivos/{nome} com Range: bytes=0-9
        - Então: status 206 com headers Content-Range, Content-Length e Accept-Ranges
        """
        resposta = http_client.get(
            f"/arquivos/{pdf_no_servidor}",
            headers={"Range": "bytes=0-9"},
        )

        assert resposta.status_code == 206
        assert "content-range" in resposta.headers
        assert "content-length" in resposta.headers
        assert resposta.headers["accept-ranges"] == "bytes"

    def test_range_valido_retorna_conteudo_correto(self, http_client, pdf_no_servidor):
        """
        Caso de Teste 08: Range válido — verificação do conteúdo
        - Dado: arquivo PDF existente no servidor
        - Quando: GET /arquivos/{nome} com Range: bytes=0-9
        - Então: corpo da resposta contém exatamente os bytes 0 a 9 do arquivo
        """
        resposta = http_client.get(
            f"/arquivos/{pdf_no_servidor}",
            headers={"Range": "bytes=0-9"},
        )

        assert resposta.status_code == 206
        assert resposta.content == PDF_MINIMO[0:10]

    def test_range_formato_invalido_retorna_400(self, http_client, pdf_no_servidor):
        """
        Caso de Teste 09: Range com formato inválido
        - Dado: arquivo PDF existente no servidor
        - Quando: GET /arquivos/{nome} com Range: bytes=abc
        - Então: status 400
        """
        resposta = http_client.get(
            f"/arquivos/{pdf_no_servidor}",
            headers={"Range": "bytes=abc"},
        )

        assert resposta.status_code == 400

    def test_range_sem_fim_retorna_400(self, http_client, pdf_no_servidor):
        """
        Caso de Teste 10: Range sem fim (aberto)
        - Dado: arquivo PDF existente no servidor
        - Quando: GET /arquivos/{nome} com Range: bytes=0-
        - Então: status 400 pois fim aberto não é suportado
        """
        resposta = http_client.get(
            f"/arquivos/{pdf_no_servidor}",
            headers={"Range": "bytes=0-"},
        )

        assert resposta.status_code == 400

    def test_range_fim_igual_ultimo_byte_retorna_206(self, http_client, pdf_no_servidor):
        """
        Caso de Teste 11: BVA — fim exatamente no último byte válido
        - Dado: arquivo PDF de N bytes (índice máximo = N-1)
        - Quando: GET /arquivos/{nome} com Range: bytes=0-(N-1)
        - Então: status 206 (fronteira válida)
        """
        fim_valido = len(PDF_MINIMO) - 1

        resposta = http_client.get(
            f"/arquivos/{pdf_no_servidor}",
            headers={"Range": f"bytes=0-{fim_valido}"},
        )

        assert resposta.status_code == 206

    def test_range_fim_alem_do_arquivo_retorna_416(self, http_client, pdf_no_servidor):
        """
        Caso de Teste 12: BVA — fim um byte além do limite
        - Dado: arquivo PDF de N bytes (índice máximo = N-1)
        - Quando: GET /arquivos/{nome} com Range: bytes=0-N
        - Então: status 416 (fronteira inválida)
        """
        fim_invalido = len(PDF_MINIMO)

        resposta = http_client.get(
            f"/arquivos/{pdf_no_servidor}",
            headers={"Range": f"bytes=0-{fim_invalido}"},
        )

        assert resposta.status_code == 416

    def test_range_inicio_maior_que_fim_retorna_416(self, http_client, pdf_no_servidor):
        """
        Caso de Teste 13: Range invertido (inicio > fim)
        - Dado: arquivo PDF existente no servidor
        - Quando: GET /arquivos/{nome} com Range: bytes=100-10
        - Então: status 416
        """
        resposta = http_client.get(
            f"/arquivos/{pdf_no_servidor}",
            headers={"Range": "bytes=100-10"},
        )

        assert resposta.status_code == 416

    def test_range_um_byte_retorna_206_com_um_byte(self, http_client, pdf_no_servidor):
        """
        Caso de Teste 14: Range de um único byte (inicio = fim)
        - Dado: arquivo PDF existente no servidor
        - Quando: GET /arquivos/{nome} com Range: bytes=0-0
        - Então: status 206 com exatamente 1 byte no corpo
        """
        resposta = http_client.get(
            f"/arquivos/{pdf_no_servidor}",
            headers={"Range": "bytes=0-0"},
        )

        assert resposta.status_code == 206
        assert len(resposta.content) == 1
        assert resposta.content == PDF_MINIMO[0:1]