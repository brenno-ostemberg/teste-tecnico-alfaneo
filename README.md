# Teste Técnico - Desenvolvedor Full Stack na Alfaneo

## Solução

Este repositório contém a solução desenvolvida para o desafio técnico da vaga de Desenvolvedor Full Stack na Alfaneo.

## Funcionalidades implementadas:

- [x] Endpoint de upload de arquivos PDF com validação de tipo
- [x] Endpoint de leitura do PDF com suporte a entrega parcial
- [x] Tratamento do header `Range`
- [x] Resposta adequada para leitura parcial do arquivo (Status 206 - Partial Content)
- [x] Suporte a arquivos grandes de forma eficiente

## Como executar:

### Com Docker:

1. Crie a imagem:
```bash
docker build -t upload-pdf .
```

2. Execute o container:
```bash
docker run -p 8000:8000 upload-pdf
```

### Com Python e PIP:

1. Crie um ambiente virtual:
```bash
python3 -m venv venv
```

2. Ative o ambiente virtual:
```bash
source ./venv/bin/activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Execute o servidor:
```bash
uvicorn main:app --reload
```

## Testes: