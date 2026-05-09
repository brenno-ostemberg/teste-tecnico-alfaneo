# Cenarios de Teste dos Endpoints

## Escopo

Este documento registra os cenarios de teste dos endpoints implementados em `routers/upload.py` e `routers/arquivos.py`, com base na suite automatizada em `tests/test_api.py`.

## POST `/upload`

### Particoes de equivalencia

| Classe | Entrada | Comportamento esperado |
| --- | --- | --- |
| CV1 | PDF valido | `200` + `caminho_do_arquivo` no corpo |
| CI1 | Nenhum arquivo | `422` |
| CI2 | Arquivo nao-PDF (`.txt`, `.png`) | `400` |
| CI3 | `content_type` adulterado | `400` |

### Cenarios

| CT | Descricao | Critério(s) | Teste automatizado |
| --- | --- | --- | --- |
| CT-001 | Upload de PDF valido retorna `200` e caminho do arquivo | CV1 | `TestPostUpload.test_upload_pdf_valido_retorna_200_e_caminho` |
| CT-002 | Upload sem arquivo retorna `422` | CI1 | `TestPostUpload.test_upload_sem_arquivo_retorna_422` |
| CT-003 | Upload de arquivo `.txt` retorna `400` | CI2 | `TestPostUpload.test_upload_arquivo_txt_retorna_400` |
| CT-004 | Upload com `content_type` adulterado retorna `400` | CI3 | `TestPostUpload.test_upload_com_content_type_adulterado_retorna_400` |

## GET `/arquivos/{nome_arquivo}`

### Particoes de equivalencia - existencia do arquivo

| Classe | Entrada | Comportamento esperado |
| --- | --- | --- |
| CV1 | Arquivo existe | Prossegue |
| CI1 | Arquivo nao existe | `404` |

### Particoes de equivalencia - header `Range`

| Classe | Entrada | Comportamento esperado |
| --- | --- | --- |
| CV1 | Sem header `Range` | `200` + arquivo inteiro |
| CV2 | `Range` valido (`bytes=0-1023`) | `206` + trecho correto |
| CI1 | Formato invalido (`bytes=abc`) | `400` |
| CI2 | Formato sem fim (`bytes=0-`) | `400` |
| CI3 | Range alem do arquivo | `416` + `Content-Range` no header |

### BVA - fronteiras do `Range`

Para um arquivo de `N` bytes, o indice maximo e `N-1`.

| Valor | Valido? | Motivo |
| --- | --- | --- |
| `fim = N-2` | Sim | Abaixo do limite |
| `fim = N-1` | Sim | Exatamente no ultimo byte |
| `fim = N` | Nao | Um byte alem do limite |
| `inicio = 0` | Sim | Primeiro byte |
| `inicio = fim` | Sim | Range de 1 byte |
| `inicio > fim` | Nao | Range invertido |

### Cenarios

| CT | Descricao | Critério(s) | Teste automatizado |
| --- | --- | --- | --- |
| CT-005 | Arquivo nao encontrado retorna `404` | CI1 | `TestGetArquivos.test_arquivo_inexistente_retorna_404` |
| CT-006 | Requisicao sem `Range` retorna `200` e arquivo completo | CV1 | `TestGetArquivos.test_sem_header_range_retorna_arquivo_completo` |
| CT-007 | Requisicao com `Range` valido retorna `206` e headers corretos | CV2 | `TestGetArquivos.test_range_valido_retorna_206_e_headers_corretos` |
| CT-008 | Requisicao com `Range` valido retorna o conteudo correto do trecho | CV2 | `TestGetArquivos.test_range_valido_retorna_conteudo_correto` |
| CT-009 | `Range` com formato invalido retorna `400` | CI1 | `TestGetArquivos.test_range_formato_invalido_retorna_400` |
| CT-010 | `Range` sem fim (`bytes=0-`) retorna `400` | CI2 | `TestGetArquivos.test_range_sem_fim_retorna_400` |
| CT-011 | `Range` com `fim = tamanho_total - 1` retorna `206` | BVA (`fim = N-1`) | `TestGetArquivos.test_range_fim_igual_ultimo_byte_retorna_206` |
| CT-012 | `Range` com `fim = tamanho_total` retorna `416` | BVA (`fim = N`) | `TestGetArquivos.test_range_fim_alem_do_arquivo_retorna_416` |
| CT-013 | `Range` com `inicio > fim` retorna `416` | BVA (`inicio > fim`) | `TestGetArquivos.test_range_inicio_maior_que_fim_retorna_416` |
| CT-014 | `Range` com `inicio = fim` retorna `206` com 1 byte | BVA (`inicio = fim`) | `TestGetArquivos.test_range_um_byte_retorna_206_com_um_byte` |

## Cobertura atual

### Cobertura por endpoint

| Endpoint | Cenarios cobertos | Qtde | Status |
| --- | --- | --- | --- |
| `POST /upload` | CT-001, CT-002, CT-003, CT-004 | 4 | Cobertura completa dos cenarios listados |
| `GET /arquivos/{nome_arquivo}` | CT-005 a CT-014 | 10 | Cobertura completa dos cenarios listados |

### Cobertura por criterio

| Criterio | Cenarios que exercitam |
| --- | --- |
| CV1 - PDF valido | CT-001 |
| CI1 - Nenhum arquivo | CT-002 |
| CI2 - Nao-PDF | CT-003 |
| CI3 - `content_type` adulterado | CT-004 |
| Arquivo existe | CT-006, CT-007, CT-008, CT-009, CT-010, CT-011, CT-012, CT-013, CT-014 |
| Arquivo nao existe | CT-005 |
| Sem `Range` | CT-006 |
| `Range` valido | CT-007, CT-008 |
| `Range` invalido | CT-009, CT-010 |
| `416` por excesso de range | CT-012, CT-013 |
| Fronteira `fim = N-1` | CT-011 |
| Fronteira `inicio = fim` | CT-014 |

## Nota sobre separacao entre CT-007 e CT-008

CT-007 e CT-008 foram mantidos separados de forma intencional.

- CT-007 valida o contrato da resposta: status e headers.
- CT-008 valida o conteudo retornado.

Misturar os dois em um unico teste viola o principio de um unico `Act` por teste e dificulta diagnosticar falhas, porque um erro de headers pode esconder um erro de conteudo, e vice-versa.
