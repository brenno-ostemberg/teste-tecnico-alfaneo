# Decisão Técnica 01: `GET /arquivos/{nome_arquivo}`

## Contexto

Este endpoint faz o download/preview de arquivos PDF armazenados localmente.
O principal requisito era permitir leitura parcial do arquivo para suportar o preview no front-end, sem perder o comportamento esperado quando o cliente não envia `Range`.

## Decisões

### 1. Requisição sem `Range` retorna o arquivo inteiro com `200`

**Contexto e problema**

Quando o cliente não envia o header `Range`, o endpoint ainda precisa responder de forma útil e compatível com o comportamento comum de servidores HTTP para arquivos estáticos.

**Solução proposta**

Retornar o arquivo completo com status `200` e indicar suporte a bytes no response.

**Alternativas consideradas**

- Retornar erro quando o header `Range` não estiver presente.
- Forçar sempre resposta parcial, mesmo sem solicitação de range.

**Tradeoffs**

- Ganha-se compatibilidade e simplicidade de consumo.
- Perde-se a oportunidade de obrigar o cliente a sempre negociar intervalo, o que não é necessário neste caso.

### 2. `Range` precisa ser parseado e validado

**Contexto e problema**

O header `Range` pode vir ausente, malformado ou com intervalo inválido. Sem validação, o endpoint ficaria sujeito a comportamento incorreto e respostas inconsistentes.

**Solução proposta**

Fazer parse e validação explícitos do `Range`.

- Se o formato estiver incorreto, retornar `400`.
- Se o intervalo solicitado ultrapassar o tamanho do arquivo, retornar `416`.

**Alternativas consideradas**

- Aceitar qualquer valor e tentar ajustar automaticamente.

**Tradeoffs**

- Ganha-se controle total sobre a resposta e previsibilidade do contrato.
- O código fica um pouco mais verboso, mas a regra de negócio fica explícita.

### 3. Resposta `206` exige headers obrigatórios

**Contexto e problema**

Uma resposta parcial precisa carregar metadados suficientes para que o cliente entenda exatamente qual fatia do arquivo foi retornada.

**Solução proposta**

Montar e devolver os headers `Content-Range`, `Content-Length` e `Accept-Ranges` no fluxo de resposta parcial.

**Alternativas consideradas**

- Retornar apenas o corpo do arquivo.
- Deixar o cliente inferir os limites do intervalo sem metadados.

**Tradeoffs**

- Ganha-se conformidade com o comportamento esperado de `206`.
- A implementação precisa calcular e manter esses metadados corretamente.

### 4. Usar `StreamingResponse` para o preview do PDF

**Contexto e problema**

O `FileResponse` do FastAPI resolve bem entrega de arquivo, mas não cobre o comportamento de `Range` de forma nativa neste cenário.
Como o front-end faz preview do PDF, a resposta precisa permitir entrega parcial de bytes com controle explícito do fluxo.

**Solução proposta**

Usar `StreamingResponse` com um iterador simples que lê o arquivo por blocos e devolve apenas o trecho solicitado.

**Alternativas consideradas**

- Usar `FileResponse` diretamente.
- Carregar o arquivo inteiro em memória antes de responder.

**Tradeoffs**

- Ganha-se controle fino sobre `206` e sobre a leitura do arquivo.
- Perde-se a simplicidade de uma resposta pronta da framework.

### 5. Definir `chunk size` em `64 KB`

**Contexto e problema**

A leitura em blocos precisa equilibrar simplicidade, uso de memória e desempenho para arquivos pequenos e médios.

**Solução proposta**

Usar `64 KB` como tamanho padrão de leitura.

**Alternativas consideradas**

- `500 KB`.
- `1 MB`.

**Tradeoffs**

- `64 KB` é um valor seguro e suficiente para o caso atual.
- Em arquivos maiores ou perfis de uso diferentes, esse valor pode precisar de ajuste após testes.

### 6. Extrair regras para funções auxiliares

**Contexto e problema**

O endpoint concentra várias regras: validação de existência, parse de header, cálculo de intervalo e montagem da resposta.

**Solução proposta**

Mover as regras mais específicas para funções auxiliares e deixar o endpoint responsável por orquestrar o fluxo.

**Alternativas consideradas**

- Colocar toda a lógica dentro da função do endpoint.
- Criar uma classe de serviço para esse fluxo.

**Tradeoffs**

- Ganha-se legibilidade e separação de responsabilidades.
- A leitura exige seguir chamadas auxiliares, mas o fluxo principal fica mais limpo.

### 7. Usar `re.fullmatch` para validar o `Range`

**Contexto e problema**

O formato do header precisa ser validado de forma estrita para evitar aceitação parcial de strings inválidas.

**Solução proposta**

Usar `re.fullmatch` com regex para extrair `inicio` e `fim` do header.

**Alternativas consideradas**

- Usar `re.match`.
- Fazer parsing manual com `split`.

**Tradeoffs**

- `fullmatch` garante que a string inteira respeite o formato esperado.
- A regex precisa ser mantida com cuidado, mas a limpeza do parsing compensa.

### 8. Validar `fim >= tamanho_total` para `416`

**Contexto e problema**

O limite superior do arquivo é indexado a partir de zero. Um fim igual ao tamanho total já extrapola o último byte válido.

**Solução proposta**

Rejeitar o range quando `fim >= tamanho_total` e responder com `416`.

**Alternativas consideradas**

- Aceitar `fim == tamanho_total` como válido.
- Ajustar automaticamente o valor para o último byte.

**Tradeoffs**

- Ganha-se correção de limite e previsibilidade.
- O cliente precisa enviar o intervalo corretamente.

## Plano de implementação

1. Receber o nome do arquivo.
2. Verificar se o arquivo existe, retornando `404` se não existir.
3. Ler o tamanho total do arquivo para uso no `Content-Range`.
4. Ler o header `Range` da requisição.
5. Se `Range` não vier, retornar o arquivo inteiro com `200`.
6. Se `Range` vier, fazer parse e validação.
   1. Se o formato for inválido, retornar `400`.
   2. Se o range ultrapassar o tamanho do arquivo, retornar `416`.
7. Calcular `inicio`, `fim` e o tamanho do pedaço.
8. Montar os headers da resposta.
9. Retornar `StreamingResponse` com status `206` e o iterador do arquivo.

## Referências

- [Documentação consultada sobre o comportamento padrão de `Range` e resposta completa com `200` quando o header não é enviado](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Range)
- [Documentação consultada sobre validação de intervalos e retorno `416` para range inválido](https://www.rfc-editor.org/rfc/rfc9110.html)
