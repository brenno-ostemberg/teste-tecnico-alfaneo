# Teste Técnico - Desenvolvedor Full Stack na Alfaneo

## Solução

Este repositório contém a solução desenvolvida para o desafio técnico da vaga de Desenvolvedor Full Stack na Alfaneo.

**Imagem do site:**

![Imagem do site](/images/ImagemDoSite.png)

## Funcionalidades implementadas:

- [x] Endpoint de upload de arquivos PDF com validação de tipo
- [x] Endpoint de leitura do PDF com suporte a entrega parcial
- [x] Tratamento do header `Range`
- [x] Resposta adequada para leitura parcial do arquivo (Status 206 - Partial Content)
- [x] Suporte a arquivos grandes de forma eficiente

Para mais detalhes sobre as funcionalidades e as decisões técnicas, acesso: [Documentacao/Decisoes-Tecnicas](docs/01-decisao-tecnica-arquivos-nome-arquivo.md)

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

3. Acesse o navegador na porta 8000: http://localhost:8000/

### Com Python e PIP:

1. Crie o ambiente virtual:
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

5. Acesse o navegador na porta 8000: http://localhost:8000/

## Testes:

Para mais detalhes sobre os cenários e critérios de teste, acesso: [Documentacao/Cenarios-De-Testes/](docs/01-cenarios-de-testes-endpoints.md)

### Como executar os testes:

Com docker:
```bash
docker run upload-pdf pytest -v
```

Com Python e PIP:
```bash
python3 -m venv venv
source ./venv/bin/activate
pip install -r requirements.txt
pytest -v
```

## Melhorias para um ambiente de produção:

- [ ] Adicionar um banco de dados para persistência de arquivos, ao invés de salvar em disco local
- [ ] Adicionar validação e sanetização dos dados streamados
- [ ] Implementar um sistema de rate limiting
- [ ] Implementar um sistema de filas para processamento de arquivos grandes
- [ ] Implementar um sistema de monitoramento e logs