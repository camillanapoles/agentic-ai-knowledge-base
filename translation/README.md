# Framework de Tradução pt-BR — Agentic AI Knowledge Base

> **Documento normativo.** Vale para tradução humana e por LLM, página por página.
> Companheiros deste framework: [`glossary.yaml`](glossary.yaml) (base terminológica),
> [`prompt-pt-BR.md`](prompt-pt-BR.md) (prompt do tradutor), [`pairs.yaml`](pairs.yaml)
> (pares origem→tradução verificados) e [`scripts/check-translation.py`](../scripts/check-translation.py)
> (QA mecânico).

---

## 0. As cinco regras de ouro (TL;DR)

1. **Traduza o texto, não o domínio.** Termo técnico consagrado em inglês continua em inglês
   (`agent`, `harness`, `prompt`, `token`, `RAG`, `fine-tuning`, `benchmark`).
2. **Código nunca é traduzido; comentário de código sempre é.** Nomes de variáveis, funções,
   flags, comandos, paths, saídas de log e mensagens de erro ficam em inglês. Comentários
   (`#`, `//`, `--`, `<!-- -->`) viram português técnico, sem inventar comentário que não existia.
3. **Nada se perde e nada se inventa.** Mesma quantidade de seções, links, imagens, tabelas e
   blocos de código do original. Zero informação nova, zero informação removida.
4. **Link, âncora e nome de arquivo são intocáveis.** Traduz-se o rótulo visível, nunca o destino.
5. **Se a tradução “soa traduzida”, ela está errada.** Português técnico direto, voz ativa,
   sem gerundismo, sem “alavancar”, sem redundância.

---

## 1. Escopo

**Dentro do escopo:** todo o conteúdo editorial de `docs/**/*.md` — títulos, parágrafos, listas,
tabelas, legendas, alt text, comentários de código, descrições de frontmatter, índice e navegação.

**Fora do escopo (nunca traduzir):**

| Item | Motivo |
|---|---|
| Nomes de produto, empresa e projeto (`LangGraph`, `Bedrock`, `Claude Code`) | Identidade própria |
| Siglas e protocolos (`MCP`, `A2A`, `RAG`, `LLM`, `SOCKS5`, `NIST AI RMF`) | Referência canônica |
| Identificadores, comandos, flags, paths, URLs, e-mails, versões | Executabilidade |
| Chaves de frontmatter (`type`, `title`, `tags`, `timestamp`) e valores de `type` | Registry fechado em `scripts/okf-verify.py` |
| Nomes de arquivo, pastas, entradas de `nav` no `mkdocs.yml` | Roteamento do site |
| Blocos de código, exceto comentários | Executabilidade |
| Citações diretas de terceiros entre aspas | Fidelidade à fonte (tradução vai entre colchetes, se necessária) |

---

## 2. A regra central: traduza o texto, preserve o domínio

Uma tradução técnica ruim quase sempre erra de duas formas opostas:

- **Super-tradução:** verter termos que a comunidade usa em inglês — “aproveitamento de
  contexto” para *context window*, “andaime” para *harness*, “orquestração de recuperação
  aumentada por geração” para *RAG*. Resultado: texto estranho e difícil de pesquisar.
- **Sub-tradução:** deixar frases inteiras em inglês por preguiça — “Este playbook cobre o
  *deployment* e o *runtime* dos agents”. Resultado: texto nem em inglês nem em português.

A regra é por **unidade de sentido**: o que é conceito do domínio fica em inglês; o que é
língua (verbo, conectivo, artigo, explicação) vai para o português.

> **Teste do engenheiro brasileiro:** a frase ficaria natural num *design doc* de uma equipe
> de plataforma em São Paulo? Se sim, está correta.

### Árvore de decisão (5 perguntas, na ordem)

1. É **nome próprio** (produto, empresa, projeto, pessoa)? → mantém como está.
2. É **sigla ou protocolo** com forma canônica em inglês? → mantém; expanda na primeira
   ocorrência em português: `MCP (Model Context Protocol)`.
3. É **comando, código, path, flag ou saída de ferramenta**? → mantém, em `code`.
4. É **termo de engenharia que a literatura pt-BR usa em inglês** (ver `glossary.yaml` →
   `keep_en`)? → mantém em inglês, sem itálico, com a flexão portuguesa quando necessário
   (“os agents”, “um harness”, “dois benchmarks”).
5. Caso contrário → **traduza**, usando o equivalente listado em `glossary.yaml` → `translate`.
   Se o termo não estiver no glossário, traduza pelo sentido e **abra uma entrada nova**.

---

## 3. Política terminológica

Quatro classes, registradas em [`glossary.yaml`](glossary.yaml):

| Classe | Comportamento | Exemplo |
|---|---|---|
| `keep_en` | Permanece em inglês, sempre com a mesma grafia | `agent`, `harness`, `prompt`, `token`, `benchmark`, `runtime`, `pipeline` |
| `keep_en_gloss` | Permanece em inglês, com tradução entre parênteses **na primeira ocorrência da página** | `fine-tuning (ajuste fino)`, `guardrails (trilhos de proteção)`, `rollout (implantação progressiva)` |
| `translate` | Vai para o português, sempre com o mesmo equivalente | `security → segurança`, `latency → latência`, `library → biblioteca`, `deployment → implantação` |
| `avoid` | Não pode aparecer na tradução | `alavancar`, `robusto` (vago), `solução` genérica, `através de` (usar “por meio de”), `deployar` |

Regras de aplicação:

- **Consistência vale mais que elegância.** A mesma palavra inglesa recebe sempre o mesmo
  tratamento em todo o documento — e em todo o site.
- **Flexão é permitida, mudança de termo não.** `harness` → “os harnesses” (plural aportuguesado)
  é aceitável; trocar por “estrutura” no meio do texto não é.
- **Primeira ocorrência expansiva:** siglas aparecem expandidas uma vez por página, na forma
  `SIGLA (Nome Completo em Inglês)`.
- **Itálico não é marcador de estrangeirismo.** Não italicize `agent`, `prompt` etc.; o texto já
  é técnico e o itálico polui a leitura.

---

## 4. Onde a tradução mora

```
docs/                     # original em inglês — NUNCA editado pela tradução
docs-pt-br/               # espelho 1:1, mesmos caminhos e nomes de arquivo
  SecurityFrameworks/anthropic-sandbox-runtime.md   # ← tradução deste caminho
mkdocs-pt-br.yml          # INHERIT: mkdocs.yml + docs_dir: docs-pt-br
```

- **Espelho exato de caminhos.** `docs/X/y.md` ⇄ `docs-pt-br/X/y.md`. Sem renomear arquivo,
  sem “traduzir” pasta.
- **Links internos relativos continuam válidos** justamente porque a árvore é idêntica — não se
  mexe em `./agent-sandboxing.md` nem em `../Standards/mcp.md`.
- **Âncoras não são traduzidas.** `[Harbor](../EvaluationFrameworks/platforms.md#harbor)` mantém
  `#harbor` mesmo que o heading traduzido seja outro; quando o heading muda de slug, **cria-se a
  âncora estável no original** (`{#harbor}`) e ela é reutilizada nas duas línguas.
- **`nav` é do site, não do texto.** O `mkdocs-pt-br.yml` herda a navegação do inglês; os títulos
  exibidos vêm do frontmatter/H1 da página traduzida.
- **Registro de progresso:** toda página traduzida entra em [`pairs.yaml`](pairs.yaml) — é o que
  o QA e a contagem de cobertura usam.

---

## 5. Frontmatter e metadados

```yaml
---
type: Playbook                                # NÃO traduzir (registry fechado)
title: Runtime de Sandbox da Anthropic        # traduzir
description: "O **Anthropic Sandbox Runtime** (`srt`) é uma ferramenta de sandbox em nível de SO…"  # traduzir
tags: [security, agentic-ai]                  # NÃO traduzir nem reordenar
timestamp: 2026-07-17T00:00:00Z              # NÃO alterar
---
```

- Traduzem-se **apenas** `title` e `description`.
- `type`, `tags`, `timestamp` e qualquer chave desconhecida permanecem byte a byte.
- Aspas duplas obrigatórias quando o valor contém `:`, `[`, `]` ou `#` (mesma regra do
  `AGENTS.md`).
- O `H1` da página repete o `title` traduzido — nunca fica em inglês “porque é o nome da seção”.

---

## 6. Regras por elemento

### 6.1 Títulos

- Traduza o título; mantenha a numeração (`## 3. Deployment` → `## 3. Implantação`).
- **Sentence case** em português: só a primeira letra e nomes próprios/termos `keep_en` em
  maiúscula. Não use Title Case (“Melhores Práticas Para O Uso De Agents” ❌ → “Melhores
  práticas para o uso de agents” ✅).
- Mantenha o mesmo nível (`#`, `##`, `###`) e a mesma ordem.
- Emojis, se existirem, ficam.

### 6.2 Parágrafos, listas e tabelas

- Preserve a **estrutura**: mesma quantidade de itens, mesmas quebras, mesmo alinhamento de
  tabela (`|---|:--:|`) e mesmas colunas.
- Traduza o conteúdo das células; **não** traduza cabeçalhos técnicos que são nomes de coluna de
  produto (`Model`, `Latency p95`) se forem dados de API — caso contrário, traduza
  (`Modelo`, `Latência p95`).
- Marcações de estado (✅ ❌ ⚠️) ficam intactas.

### 6.3 Ênfase e código inline

- `**negrito**`, `*itálico*`, `~~riscado~~`: mantêm a posição e o alvo semântico.
- `` `code` `` é **intocável**: `srt`, `failIfUnavailable`, `npm install -g …`, `HTTP/SOCKS5`.
- Um `code` span não ganha nem perde crases na tradução.

### 6.4 Links e imagens

```markdown
[Agent Sandboxing — Cross-Vendor Overview](./agent-sandboxing.md)   ← original
[Sandbox de agents — visão entre fornecedores](./agent-sandboxing.md) ← traduzido
```

- **Destino intacto** (URL, caminho relativo, âncora). Traduz-se só o texto do link.
- Link externo cujo rótulo é o título de uma obra mantém o título original, com tradução entre
  parênteses se ajudar: `[The AI-native SDLC playbook](…)` → `[The AI-native SDLC playbook
  (playbook de SDLC nativo de IA)](…)`.
- Imagens: `src` intacto, **alt text traduzido** (`![Arquitetura interna do agent](…)`).
- Nunca “conserte” um link quebrado durante a tradução — registre e corrija no inglês.

### 6.5 Blocos de código — a regra dos comentários

```bash
# Verifica se o bubblewrap está instalado antes de iniciar o sandbox
command -v bwrap >/dev/null || echo "bwrap ausente"
```

- **Código:** byte a byte igual ao original. Nomes de variáveis, funções, flags, mensagens de
  saída, `echo`, paths — tudo em inglês.
- **Comentários:** traduzidos para português técnico, mantendo o marcador (`#`, `//`, `--`,
  `<!-- -->`) e a indentação originais.
- **Não crie comentário novo** onde não havia; **não apague** comentário existente.
- **Strings de UI/log/erro** permanecem no idioma original — elas são o artefato, não a prosa.
- Docstrings seguem a regra de comentário; assinaturas (`def`, `function`, parâmetros) não.

### 6.6 Diagramas e Mermaid

- Sintaxe (`graph TD`, `-->`, `subgraph`) intacta.
- Rótulos visíveis traduzidos: `A[Agent] --> B[LLM]` → `A[Agent] --> B[LLM]` (termos `keep_en`
  ficam); rótulos em prosa (“Falha na validação”) traduzem.
- Blocos C4/PlantUML: mesma regra.

### 6.7 Citações e referências

- Seção `## References` → `## Referências` (título traduz), mas **as entradas mantêm o título
  original** e a URL.
- Citação direta de terceiro: mantenha o original entre aspas e, se indispensável, traduza entre
  colchetes — sem inventar paráfrase.

### 6.8 Números, datas, unidades e moeda

- Prosa em pt-BR: `1.000 execuções`, `1,5 s`, `US$ 0,003 por 1K tokens`, `R$`.
- Datas em texto: `21 de agosto de 2026`. Em tabelas comparativas e frontmatter, mantenha o
  formato original (`2026-08-21`).
- **Dados de benchmark e métricas copiadas de fonte** mantêm o formato da fonte (`~4.1k stars`,
  `p95 2.3s`) — não “corrija” para `4,1 mil` se é um número reportado.
- Percentuais: `35%`.

---

## 7. Guia de estilo

- **Voz ativa e impessoal**, como documentação de engenharia: “o sandbox bloqueia o domínio”,
  não “o domínio é bloqueado pelo sandbox” quando o agente é claro.
- **Presente do indicativo.** “A ferramenta aplica a política”, não “a ferramenta estará
  aplicando”.
- **Sem gerundismo** (“vamos estar fazendo”, “estará rodando”) e **sem futuro perifrástico**
  desnecessário.
- **Frases curtas.** Se o original tem 45 palavras em inglês, o português não precisa de 60 —
  corte o que for redundante, sem perder informação.
- **Não traduza “você” do inglês genérico** (“you can…”) para tratamento formal; use
  impessoal/infinitivo: “é possível…”, “basta…”, “configure…”.
- **Travessão** com espaços (` — `) no lugar do em dash inglês.
- **Aspas** retas em código, curvas (“ ”) em prosa.
- **Dois-pontos e ponto final** dentro da pontuação da frase, como no original.
- **Não introduza anglicismo evitável:** “deployar” → “fazer o deploy”; “startar” → “iniciar”;
  “performar” → “ter desempenho”.

### Falsos cognatos e armadilhas frequentes

| Inglês | Errado | Certo |
|---|---|---|
| `eventual` | “eventual” (talvez) | “final”, “resultante” |
| `actually` | “atualmente” | “na verdade” |
| `library` | “livraria” | “biblioteca” |
| `application` | “aplicativo” (só mobile) | “aplicação” |
| `currently` | “correntemente” | “atualmente” |
| `data` (plural) | “dados” sempre | “dados” (pt-BR trata como plural/coletivo) |
| `support` (verbo) | “suportar” (tolerar) | “oferecer suporte a”, “permitir” |
| `issue` | “issue” | “problema”, “tíquete” (quando for ticket) |
| `to deploy` | “deployar” | “fazer o deploy”, “implantar” |
| `production` | “produção” (de filme) | “produção” (ambiente) — mas `production-ready` fica em inglês |
| `feature` | “feature” | “recurso”, “funcionalidade” |

---

## 8. Exemplos canônicos

| Original | ❌ Errado | ✅ Certo |
|---|---|---|
| `agents invoke tools through MCP servers` | “agentes invocam ferramentas por meio de servidores MCP” | igual — MCP permanece, o resto é português natural |
| `the harness applies a least-privilege envelope` | “o arreio aplica um envelope de menor privilégio” | “o harness aplica um envelope de privilégio mínimo” |
| `Fine-tuning improves latency` | “Ajuste fino melhora a latência” | “Fine-tuning (ajuste fino) melhora a latência” |
| `You can install it via npm` | “Você pode instalar via npm” | “A instalação é feita via npm” |
| `This is a research preview` | “Isto é uma prévia de pesquisa” | “Este é um research preview” (nome do estágio de release) |
| `guardrails prevent prompt injection` | “trilhos de proteção evitam injeção de comando” | “guardrails (trilhos de proteção) evitam prompt injection” |
| `Robust orchestration` | “Orquestração robusta” | “Orquestração resiliente” (diga *o que* é resiliente) |
| `# check if bubblewrap is installed` | `# check if bubblewrap is installed` | `# verifica se o bubblewrap está instalado` |

---

## 9. Processo (por página)

1. **Seleção.** Escolha o próximo arquivo por ordem de `mkdocs.yml` (navegação = ordem de leitura).
2. **Pré-leitura (5 min).** Liste os termos da página que estão no `glossary.yaml`; se aparecer
   termo novo recorrente, **abra a entrada no glossário antes de traduzir**.
3. **Tradução em um passe.** Traduza de cima para baixo, na ordem dos elementos da seção 6.
   Não reescreva o conteúdo, não “melhore” o autor.
4. **Autoverificação mecânica.** `python scripts/check-translation.py docs/<x>.md docs-pt-br/<x>.md`
   — corrija até sair `OK`.
5. **Segunda passada adversarial.** Releia procurando especificamente: inglês residual em prosa,
   termo `keep_en` traduzido, comentário de código não traduzido, frase que “cheira a tradução”.
6. **Registro.** Adicione o par em `pairs.yaml` e commite (um arquivo por commit, mensagem
   `i18n(pt-BR): translate <path>`).
7. **Amostragem humana.** 1 em cada 10 páginas passa por revisor humano antes de entrar no site.

**Critério de saída de cada etapa:** arquivo passa no `check-translation.py` **e** no checklist
da seção 11. Sem exceção.

---

## 10. QA

### 10.1 Automático — `scripts/check-translation.py`

Verifica, comparando original ⇄ tradução:

| # | Regra |
|---|---|
| 1 | Frontmatter: mesmas chaves; `type`, `tags`, `timestamp` idênticos |
| 2 | Mesma quantidade e mesma ordem de níveis de heading |
| 3 | Mesma quantidade de blocos de código, mesma linguagem, conteúdo idêntico **exceto comentários**, que devem estar traduzidos |
| 4 | Conjunto de `code` inline idêntico (identificadores não mudam) |
| 5 | Lista de destinos de link idêntica e na mesma ordem; links internos `.md` existem |
| 6 | Lista de `src` de imagens idêntica; `alt` preenchido em português |
| 7 | Todo termo `keep_en` presente no original aparece na tradução |
| 8 | Nenhum termo da lista `avoid` na tradução |
| 9 | Nenhum parágrafo de prosa idêntico ao original (inglês esquecido) |

### 10.2 Revisão adversarial (humano/LLM, segunda passada)

Checklist de 10 perguntas — qualquer “não” reprova:

1. Alguma frase em inglês que não seja termo de domínio?
2. Algum termo `keep_en` vertido para português?
3. Algum comentário de código ainda em inglês?
4. Algum identificador/comando “traduzido”?
5. Os títulos estão em sentence case?
6. A numeração das seções bate 1:1 com o original?
7. Tabelas mantêm colunas e alinhamento?
8. Alguma frase com gerundismo, “alavancar”, “robusto” vago ou “através de”?
9. Alguma informação acrescentada ou perdida em relação ao original?
10. Você assinaria esse texto como documentação da sua equipe?

---

## 11. Definição de pronto (DoD)

Uma página só é considerada traduzida quando **todos** os itens são verdadeiros:

- [ ] `scripts/check-translation.py` retorna `OK` (0 violações)
- [ ] diff estrutural com o original: mesmos headings, tabelas, listas, imagens, blocos de código
- [ ] frontmatter: `title` e `description` em pt-BR; `type`/`tags`/`timestamp` intactos
- [ ] links internos resolvem no `mkdocs build` do site pt-BR (zero `WARNING` de link)
- [ ] glossário aplicado; termos novos adicionados a `glossary.yaml`
- [ ] par registrado em `pairs.yaml`
- [ ] segunda passada adversarial feita e registrada no PR
- [ ] mensagem de commit no padrão `i18n(pt-BR): translate <path>`

---

## 12. Manutenção do glossário

- Termo novo **recorrente** (aparece em ≥3 páginas) → vira entrada antes da terceira tradução.
- Cada entrada tem: `en`, `pt` (quando aplicável), `class`, `notes` com o motivo da decisão.
- Mudou uma decisão? Atualize o glossário **e** faça uma passada de correção (`grep` pelo termo)
  nas páginas já traduzidas, na mesma PR.
- O glossário é versionado com o conteúdo: divergência entre glossário e texto é bug.

---

## 13. Anti-padrões

| Anti-padrão | Por que é ruim | Correção |
|---|---|---|
| Traduzir `harness` como “arreio/andaime” | termo inexistente na comunidade | manter `harness` |
| Deixar “Overview” em inglês no heading | heading é prosa | “Visão geral” |
| Traduzir `npm install -g @anthropic-ai/sandbox-runtime` | quebra o comando | manter o comando |
| Traduzir nome de variável `failIfUnavailable` | quebra a referência | manter; explique em português |
| Encurtar tabela “porque em português fica longo” | perda de informação | mantenha colunas; encurte a redação |
| Acrescentar “(em inglês, *agent*)” em toda linha | ruído | glosa só na primeira ocorrência |
| Reescrever exemplos com dados “mais atuais” | invenção | fidelidade ao original |

---

## 14. Prompt do tradutor

Use [`prompt-pt-BR.md`](prompt-pt-BR.md): ele contém o prompt de sistema, o template de tarefa,
a passada de autorrevisão e o formato de saída esperado. O prompt **importa** este documento e o
`glossary.yaml` como contrato — não os repita à mão.
