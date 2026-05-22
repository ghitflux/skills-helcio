# skills-helcio

Coleção de skills do [Claude Code](https://claude.com/claude-code) que estendem o agente com capacidades específicas de análise de marketing digital e tráfego pago.

Cada subpasta é uma skill independente que pode ser instalada copiando para `~/.claude/skills/`.

## Skills disponíveis

### [ads-creatives-pro](./ads-creatives-pro)

Análise visual de criativos Meta Ads com mídia em alta resolução. Foca em decisões de alocação de budget baseadas em performance por criativo.

**O que faz:**
- Busca top criativos de qualquer conta Meta Ads
- Carrega imagens HD (1080x1080+) e vídeos streamáveis
- Separa métricas por objetivo da campanha (CPP para vendas, CPL para leads)
- Gera relatórios HTML visuais com identidade do cliente/artista
- Filtros por objetivo, conta, ordenação por performance
- Link direto para o Ads Manager + URL destino do anúncio

**Diferencial:**
- Mostra **CPP + CPL lado a lado** mesmo em campanhas LEADS — revela quando uma campanha de leads também gera compras diretas (sinal pra escalar)
- Auto-extração de paleta de cores do Instagram do artista (com fallback curado)
- Reutilizável para qualquer cliente via `clientes.yaml`

## Instalação

```bash
# Clonar o repo
git clone https://github.com/ghitflux/skills-helcio.git
cd skills-helcio

# Copiar uma skill específica
cp -r ads-creatives-pro ~/.claude/skills/

# Configurar
cd ~/.claude/skills/ads-creatives-pro
cp clientes.yaml.example clientes.yaml
# editar clientes.yaml com seus dados
```

## Pré-requisitos

- [Claude Code](https://claude.com/claude-code) instalado
- Python 3.11+
- Token de acesso da Meta Ads API (para skills *-ratos e ads-creatives-pro)
- Instalação das dependências por skill (cada SKILL.md tem instruções)

## Estrutura típica de uma skill

```
nome-da-skill/
├── SKILL.md              # Documentação principal (lida pelo Claude)
├── README.md             # README humano (opcional)
├── aprendizados.md       # Regras aprendidas ao longo do uso
├── *.yaml.example        # Templates de configuração
├── scripts/              # Scripts Python executáveis
│   ├── *.py
│   └── lib/              # Bibliotecas compartilhadas
├── templates/            # Templates HTML/Markdown (se aplicável)
├── references/           # Documentação técnica de referência
└── data/                 # Dados locais (gitignored)
```

## Segurança

**Não comitar:**
- `.env` (tokens de API)
- `clientes.yaml` (IDs de contas de clientes)
- Pasta `data/` (dados de relatórios gerados)
- `avatars/` (imagens baixadas)

Todos esses padrões estão no `.gitignore` do repo.

## Licença

MIT — ver [LICENSE](./LICENSE).

## Contribuindo

Issues e PRs são bem-vindos. Para skills com escopo específico de cliente (`*-ratos`, etc), considere abrir uma issue antes pra alinhar a abordagem.

---

**Autor:** Helcio Venâncio · [@ghitflux](https://github.com/ghitflux)
