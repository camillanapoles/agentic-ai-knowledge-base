---
type: Playbook
title: Anthropic Sandbox Runtime
description: "O **Anthropic Sandbox Runtime** (`srt`) é uma ferramenta leve de sandbox em nível de SO que impõe restrições de filesystem e de rede a processos arbitrários sem exigir um container"
tags: [security, agentic-ai]
timestamp: 2026-07-17T00:00:00Z
---
# Anthropic Sandbox Runtime

## Visão geral

O **Anthropic Sandbox Runtime** (`srt`) é uma ferramenta leve de sandbox em nível de SO que impõe restrições de filesystem e de rede a processos arbitrários sem exigir um container. Lançado pela Anthropic como research preview, seu caso de uso principal é colocar **servidores MCP (Model Context Protocol)** em sandbox para limitar suas capacidades — restringindo quais arquivos eles podem ler ou escrever e quais endpoints de rede podem alcançar — sem a sobrecarga de um runtime de container completo.

Disponível como pacote npm (`@anthropic-ai/sandbox-runtime`), com ~4.1k estrelas no GitHub e licença Apache-2.0, ele é voltado a desenvolvedores que querem controle mais rígido sobre as ferramentas que seus agents invocam.

## Principais recursos

- **Isolamento de filesystem** — padrões deny-then-allow para leitura; modelo allow-only para escrita; granularidade configurável por path
- **Isolamento de rede** — modelo allow-only com proxies HTTP/SOCKS5 que filtram o tráfego por portas de localhost (macOS) ou sockets Unix (Linux); bloqueia todos os domínios fora da lista
- **Controle de sockets Unix** — restringe o acesso a sockets IPC locais usados por processos
- **Monitoramento de violações** — alertas em tempo real para quebras de sandbox (macOS); log de eventos para forense de violações

## Arquitetura

O sandbox usa primitivas nativas do SO em vez de containerização, o que resulta em menor sobrecarga:

| Plataforma | Mecanismo | Filtragem de rede |
|---|---|---|
| macOS | `sandbox-exec` com perfis de segurança Seatbelt gerados dinamicamente | Proxies HTTP e SOCKS5 vinculados a portas de localhost |
| Linux | `bubblewrap` com isolamento de network namespace | Proxies HTTP e SOCKS5 vinculados a sockets Unix |
| Windows | Ainda não suportado | — |

Ambas as plataformas usam uma abordagem de duas camadas: uma camada aplica a política de restrição no nível do SO; uma segunda camada aplica filtragem por proxy ao tráfego de rede que passa pela primeira.

O código-fonte é distribuído tanto como **ferramenta de CLI** quanto como **biblioteca reutilizável**, permitindo integração programática em harnesses de agents.

## Caso de uso principal — sandbox de servidores MCP

Servidores MCP são processos de terceiros que os agents invocam para obter ferramentas e recursos. Sem sandbox, um servidor MCP comprometido ou com mau comportamento poderia:

- Exfiltrar arquivos do filesystem do host
- Fazer chamadas para endpoints de rede arbitrários
- Escalar capacidades além do que o agent pretende conceder

Envolver cada servidor MCP com `srt` aplica um envelope de privilégio mínimo no nível do SO: o processo do servidor só consegue acessar os paths de filesystem e os destinos de rede explicitamente permitidos em sua política, independentemente das instruções que o agent envie a ele.

## Instalação

```bash
npm install -g @anthropic-ai/sandbox-runtime
```

O Linux exige `bubblewrap`, `socat` e `ripgrep` como dependências de sistema.

## Melhores práticas

| Desafio | Descrição | Mitigação |
|---|---|---|
| Privilégio excessivo do servidor MCP | Servidores MCP rodam como processos do SO host com as permissões do usuário que os invoca | Envolva cada processo de servidor MCP com `srt`; defina uma allowlist explícita de paths e domínios |
| Acesso lateral a arquivos | Uma ferramenta MCP comprometida lê arquivos fora do escopo previsto | Configure a política de filesystem deny-then-allow limitada ao diretório do projeto apenas |
| Exfiltração não intencional | Uma ferramenta do agent envia dados para um endpoint remoto não previsto | Use o modo allow-only de rede; liste apenas os endpoints que a ferramenta deve alcançar |
| Pontos cegos de violação | Quebras de sandbox acontecem em silêncio, o que dificulta a forense | Habilite o monitoramento de violações; encaminhe os alertas para o seu stack de observabilidade |
| Sobrecarga de container | Containers Docker/OCI completos são pesados demais para isolamento por ferramenta | O `srt` usa primitivas nativas do SO (Seatbelt / bubblewrap) para isolamento leve por processo |

## Relação com a arquitetura de segurança mais ampla

O `srt` cobre uma camada específica: **isolamento do envelope de execução para processos invocados por MCP**. Ele complementa, mas não substitui:

- **Filtragem de entrada/saída** — ainda necessária na fronteira do agent para defesa contra prompt injection
- **Gestão de identidade e credenciais** — o `srt` não gerencia segredos nem autenticação
- **Mecanismos de política** (ex.: Microsoft AGT) — verificações determinísticas de política antes da execução, que operam acima da camada do SO
- **Observabilidade** — faça o tracing das chamadas de ferramentas do seu agent junto com os logs de violação do `srt` para cobertura de auditoria completa

## Veja também

- [Sandbox de agents — visão entre fornecedores](./agent-sandboxing.md)
- [Model Context Protocol (MCP)](../Standards/mcp.md)
- [Segurança de agents — melhores práticas de produção](../ProductionBestPractices/security.md)
- [Visão geral de segurança em IA agêntica](./Readme.md)
- [Agent Governance Toolkit (Microsoft)](./agent-governance-toolkit.md)
- [Anthropic — visão de IA agêntica](../AllThingsAnthropic/README.md)
- [AI-Native SDLC (playbook da Anthropic)](../SoftwareAIFactory/ai-native-sdlc.md) — a configuração de sandbox via managed-settings que este playbook recomenda para jobs de CI/CD de agents (allowlist de rede, negação de arquivos de credenciais, `failIfUnavailable` como gate obrigatório)

## Referências

- [anthropic-experimental/sandbox-runtime](https://github.com/anthropic-experimental/sandbox-runtime) — repositório no GitHub; Apache-2.0; ~4.1k estrelas; research preview de sandbox de processos em nível de SO voltado a servidores MCP
- [The AI-native SDLC playbook (playbook de SDLC nativo de IA)](https://claude.com/resources/articles/the-ai-native-sdlc-playbook) — Anthropic (21 de agosto de 2026). Fonte da configuração de sandbox via managed-settings recomendada para jobs de CI/CD de agents: allowlist de rede no nível do SO, negação de arquivos de credenciais, `failIfUnavailable` como gate obrigatório e remoção de secrets nomeados dos ambientes de comando em sandbox.
