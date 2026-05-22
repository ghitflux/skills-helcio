# ads-creatives-pro

Skill do Claude Code para **análise visual de criativos Meta Ads** com mídia em alta resolução, métricas por anúncio e relatórios visuais. Foco em decisão de alocação de budget baseada em performance por criativo.

> Para a documentação completa que o Claude consome, ver [SKILL.md](./SKILL.md).
> Para regras aprendidas durante o uso, ver [aprendizados.md](./aprendizados.md).

## O que faz

- Busca **top criativos** de qualquer conta Meta Ads (ad-level, não campanha)
- Carrega **imagens HD** (1080x1080+) e **vídeos streamáveis** via API oficial
- Mostra **CPP + CPL lado a lado** quando ambos existem
- Filtros por objetivo (COMPRAS/LEADS/TRAFFIC), conta, ordenação
- **Funil visual** por criativo: impressões → LPV → ATC → CHK → BUY
- Link direto para **Meta Ads Manager** + URL de destino
- **Auto-extrai paleta** de cores do Instagram do artista
- **Reutilizável** para qualquer cliente via `clientes.yaml`

## Instalação

```bash
# 1. Clonar e copiar pra pasta de skills do Claude
git clone https://github.com/ghitflux/skills-helcio.git
cp -r skills-helcio/ads-creatives-pro ~/.claude/skills/

# 2. Instalar deps Python
pip install facebook-business pyyaml pillow colorthief

# 3. Configurar token Meta (se não tiver da meta-ads-ratos)
# A skill reutiliza o token de ~/.claude/skills/meta-ads-ratos/.env

# 4. Criar seu clientes.yaml
cd ~/.claude/skills/ads-creatives-pro
cp clientes.yaml.example clientes.yaml
# editar com seus clientes/perfis
```

## Uso rápido

```bash
# Listar clientes cadastrados
python scripts/fetch_creatives.py list-clients

# Auto-extrair brand do Instagram (opcional, 1x por perfil)
python scripts/fetch_brand_identity.py extract --client meu-cliente --profile artista-um

# Buscar top criativos de um perfil
python scripts/fetch_creatives.py fetch \
  --client meu-cliente \
  --profile artista-um \
  --since 2026-04-01 --until 2026-04-30 \
  --top 15 --min-spend 500

# Gerar relatório visual
python scripts/generate_report.py \
  --client meu-cliente \
  --profiles artista-um,artista-dois \
  --since 2026-04-01 --until 2026-04-30 \
  --output ./relatorio.html
```

## Estrutura

```
ads-creatives-pro/
├── SKILL.md                   # Doc principal (Claude lê)
├── README.md                  # Este arquivo
├── aprendizados.md            # Regras aprendidas
├── clientes.yaml.example      # Template de config
├── scripts/
│   ├── fetch_creatives.py     # Busca top ads com HD media
│   ├── fetch_brand_identity.py # Auto-extract IG brand
│   ├── apply_default_brands.py # Aplica paletas curadas
│   ├── generate_report.py     # Gera HTML visual
│   └── lib/
│       ├── api.py             # Wrapper Meta API
│       └── creatives.py       # Parsing + HD media
└── references/
    ├── creative-fields.md     # Campos da API documentados
    └── design-patterns.md     # Padrões visuais por nicho
```

## Métricas suportadas

| Sigla | O que é | Cálculo |
|---|---|---|
| **CPP** | Custo por Compra | spend / purchases |
| **CPL** | Custo por Lead | spend / leads |
| **CPC** | Custo por Clique | spend / clicks |
| **CTR** | Click-Through Rate | clicks / impressions |
| **CPM** | Custo por Mil Impressões | (spend / impressions) × 1000 |

### Regra de exibição por objetivo

| Tipo de campanha | Métricas mostradas |
|---|---|
| OUTCOME_SALES (Compras) | **CPP** (principal) + CPL (se houve leads) |
| OUTCOME_LEADS (Leads) | **CPL** (principal) + **CPP** (se houve compras) |
| OUTCOME_TRAFFIC | CPC (principal) + CPP (se houve compras) |

## Dependências

- `facebook-business` (SDK Meta oficial)
- `pyyaml` (config)
- `pillow` + `colorthief` (extração de paleta de avatars)
- `Python 3.11+`

## Licença

MIT — ver [LICENSE](../LICENSE) no root do repo.
