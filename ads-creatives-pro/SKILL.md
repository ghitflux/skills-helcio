---
name: ads-creatives-pro
description: Análise visual de criativos Meta Ads com imagens HD, vídeos e métricas por anúncio. Gera relatórios visuais bonitos com identidade do cliente/artista usando UI/UX Pro Max. Foca em CTR, CPA, CPP, compras e leads para decisões de budget. Triggers: /ads-creatives-pro, analise de criativos, relatório de criativos, top criativos, performance de anúncios, criativos vencedores, melhores criativos.
---

# Ads Creatives Pro

Skill especializada em **análise visual de criativos Meta Ads** com mídia em alta resolução, preview de anúncios, e relatórios visuais profissionais. Foco em decisão de alocação de budget baseada em performance por criativo.

## Quando usar

- Análise de quais **criativos** estão performando melhor (não conta, não campanha — criativo individual)
- Decidir onde **alocar verba** baseado em CTR, CPA, compras geradas
- Gerar **relatório visual** com galeria de criativos, métricas e preview
- Comparar performance de criativos entre **artistas/clientes**
- Identificar **padrões vencedores** (hooks, copy, imagens) que podem ser replicados
- Briefing de criativos novos baseado em data dos top performers

## Quando NÃO usar

- Análise de campanhas (use `meta-ads-ratos`)
- Análise de conta geral (use `ads-ratos`)
- Criação de campanhas/anúncios (use `meta-ads-ratos create`)

## Dependências

- **meta-ads-ratos**: token, contas.yaml — esta skill consome dados via Meta API
- **ui-ux-pro-max**: design system para gerar relatórios visuais bonitos
- **Python**: `facebook-business`, `pyyaml`, `pillow` (para extrair cores de avatars), `colorthief`

## Setup inicial

```bash
# Instalar deps adicionais (uma vez)
pip install pyyaml pillow colorthief

# Verificar token meta-ads-ratos (esta skill reutiliza)
cat ~/.claude/skills/meta-ads-ratos/.env
```

A skill **reutiliza o token** da meta-ads-ratos (`META_ADS_TOKEN`, `META_APP_ID`). Não precisa configurar de novo.

## Arquivos principais

```
ads-creatives-pro/
├── SKILL.md                    # Este arquivo
├── clientes.yaml               # Cadastro de clientes/artistas
├── scripts/
│   ├── fetch_creatives.py      # Busca top criativos com mídia HD
│   ├── fetch_brand_identity.py # Auto-extrai brand do IG (logo, cores)
│   ├── generate_report.py      # Gera HTML visual
│   └── lib/
│       ├── api.py              # Wrapper Meta API
│       ├── creatives.py        # Parsing de criativos
│       └── visual.py           # Helpers visuais
├── templates/
│   └── gallery.html.template   # Template do relatório
├── data/                       # Cache de dados (gitignored)
├── references/
│   ├── creative-fields.md      # Campos da API documentados
│   └── design-patterns.md      # Padrões visuais por tipo de cliente
└── aprendizados.md
```

## Cadastro de clientes (clientes.yaml)

**Arquivo:** `clientes.yaml`

Cada cliente tem uma lista de "perfis" (artistas, marcas, sub-projetos). Cada perfil é vinculado a 1+ conta de anúncio.

```yaml
clientes:
  nonstop:
    nome: "Nonstop Produções"
    cor_principal: "#0a0a0f"
    logo_url: "https://nonstop.com.br/logo.png"
    perfis:
      - slug: bruna-louise
        nome: "Bruna Louise"
        show: "Meus 15 Anos"
        instagram: "@brunalouisecomedia"
        instagram_id: ""           # opcional, auto-extraído se vazio
        contas:
          - { id: "act_3008330836223591", tipo: "LC" }
          - { id: "act_1372793684089279", tipo: "PP" }
        brand:
          # Se vazio, é auto-extraído do Instagram
          color_primary: ""
          color_secondary: ""
          avatar_url: ""
```

## Como usar

### 1. Listar clientes/artistas cadastrados

```bash
python scripts/fetch_creatives.py list-clients
```

### 2. Analisar criativos de um artista (período específico)

```bash
python scripts/fetch_creatives.py fetch \
  --client nonstop \
  --profile bruna-louise \
  --since 2026-04-01 --until 2026-05-21 \
  --top 30 --min-spend 500
```

Retorna JSON em `data/{client}/{profile}_{period}.json` com:
- ad_id, ad_name, creative_id
- Image URL HD (1080x1080+) ou video stream URL
- Métricas: spend, impressions, clicks, ctr, cpc, cpm
- Conversões: purchases, leads, add_to_cart, initiate_checkout, view_content
- Custos: CPP (cost per purchase), CPL (cost per lead), CPA (compute based on objective)
- Objetivo da campanha (LEADS / SALES / TRAFFIC / etc)
- Ad preview link (Meta Ads Manager)
- Body/title/CTA do criativo

### 3. Extrair identidade visual do artista (auto)

```bash
python scripts/fetch_brand_identity.py extract \
  --client nonstop --profile bruna-louise
```

Lê o `instagram_id` da conta vinculada, busca:
- Avatar URL (foto de perfil)
- Cores dominantes (top 5 via colorthief)
- Nome e bio (contexto)

Salva automaticamente no `clientes.yaml` (campos `brand.*`).

### 4. Gerar relatório visual

```bash
python scripts/generate_report.py \
  --client nonstop \
  --profiles bruna-louise,renato-albani,whindersson-nunes,deive-leonardo \
  --since 2026-04-01 --until 2026-05-21 \
  --output d:/tmp/relatorio-criativos.html
```

Gera HTML self-contained com:
- Header com logo do cliente + nome
- Filtros por artista, objetivo (LEADS/COMPRAS), CPP
- Cards de criativos com imagem HD/vídeo player
- Métricas detalhadas por criativo
- Link preview pro Meta Ads Manager
- Comparativo de performance entre criativos
- Insights automatizados (top hooks, padrões)

## Métricas por criativo (objetivo de análise)

A skill **separa métricas por objetivo da campanha**:

### Campanhas de COMPRAS (OUTCOME_SALES)
- **CPP** = spend / purchases  (Cost Per Purchase)
- **ROAS estimado** = se conversion_value disponível
- **Funil**: impressions → clicks → atc → checkout → purchase
- Conv rates por etapa

### Campanhas de LEADS (OUTCOME_LEADS)
- **CPL** = spend / leads
- **Qualidade**: lead → purchase (se rastreável)
- **CPA blended** = spend / (leads + purchases)
- Form completion rate (Instant Forms)

### Campanhas de TRAFFIC/AWARENESS
- **CPC** = spend / clicks
- **CTR** = clicks / impressions
- **CPM** = spend / impressions * 1000

## Identidade visual

A skill **busca automaticamente** do Instagram do artista:

1. **Avatar** (`profile_picture_url`) → mostrada no header do relatório
2. **Cores dominantes** (extração via colorthief de Pillow):
   - Cor primária = mais frequente no avatar
   - Cor secundária = 2ª mais frequente
3. **Nome + bio** → contexto adicional no header

Se o artista ainda não tem brand extraída, a skill faz isso automaticamente antes de gerar o relatório.

## Integração com ui-ux-pro-max

Antes de gerar o relatório, a skill **consulta ui-ux-pro-max** para:

```bash
python ~/.claude/skills/ui-ux-pro-max/scripts/search.py \
  "entertainment dashboard dark glassmorphism" \
  --domain style
```

Aplica:
- Style: Dark Mode (OLED) ou Bento Grid
- Typography: Inter (já padrão)
- Color: derivada do Instagram do artista
- Components: cards, filtros, badges seguindo Material/HIG

## Mídia em alta resolução

### Imagens
1. Busca `image_hash` no creative
2. Call `act_X/adimages?hashes=['HASH']` para obter URL original
3. Cache local em `data/{client}/images/{hash}.jpg` (opcional)

### Vídeos
1. Busca `video_id` no creative
2. Call `/{video_id}?fields=source,picture,thumbnails` para obter:
   - `source`: URL MP4 streamable
   - `picture`: thumbnail
   - `thumbnails.data[].uri`: array de frames
3. Embed via HTML5 `<video controls>` no relatório

### Preview do Anúncio (Meta Ads Manager)
1. Call `/{ad_id}/previews?ad_format=DESKTOP_FEED_STANDARD`
2. Retorna iframe URL que renderiza o anúncio como aparece no feed
3. Inserir no relatório como botão "Ver no Ads Manager"

## Aprendizados

Ler **aprendizados.md** antes de gerar qualquer relatório. Contém:
- Insights sobre o cliente (Nonstop: estrutura LC vs PP é orçamento, não estratégia)
- Padrões visuais que funcionam por cliente
- Erros comuns a evitar

## Reutilização para outros clientes

Pra adicionar um novo cliente:

1. Adicionar bloco no `clientes.yaml` com perfis/contas
2. Rodar `fetch_brand_identity.py` para extrair brand automaticamente
3. Pronto — todos os scripts já funcionam

Cada cliente tem sua própria pasta em `data/{cliente}/` para isolamento.

## Comandos rápidos

| Necessidade | Comando |
|---|---|
| Listar clientes | `fetch_creatives.py list-clients` |
| Buscar criativos | `fetch_creatives.py fetch --client X --profile Y` |
| Auto-brand do IG | `fetch_brand_identity.py extract --client X --profile Y` |
| Gerar relatório | `generate_report.py --client X --profiles Y,Z` |
| Limpar cache | `rm -rf data/{cliente}/` |
