# Design Patterns por Tipo de Cliente

Padrões visuais que funcionam bem para diferentes nichos. Aplicar via `--design-system` da ui-ux-pro-max.

## Entretenimento / Comédia (Bruna, Albani, Whindersson, Arianna)

```bash
python ~/.claude/skills/ui-ux-pro-max/scripts/search.py \
  "entertainment comedy entertainment dark vibrant" \
  --design-system
```

**Recomendações:**
- **Estilo**: Dark Mode (OLED) + Glassmorphism leve
- **Cores**: Derivar do Instagram do artista (extração automática)
  - Bruna: roxo/rosa
  - Albani: azul/cyan
  - Whindersson: laranja/vermelho
  - Arianna: lilás/laranja
- **Fonts**: Inter (sans serif), Fira Code para números
- **Hooks visuais**: Glow effects sutis, gradientes nas bordas
- **Imagens**: Aspect ratio 1:1 para feed, 9:16 para stories/reels

## Religioso / Cristão (Deive Leonardo)

```bash
python ~/.claude/skills/ui-ux-pro-max/scripts/search.py \
  "spiritual christian elegant minimal" \
  --design-system
```

**Recomendações:**
- **Estilo**: Minimalism + Dark Mode com toques dourados
- **Cores**: Azul + dourado (#3B82F6 + #FBBF24)
- **Fonts**: Serif para títulos (Playfair, Lora), Inter para corpo
- **Tom**: Mais sério, menos "vibrant"

## Infantil / Família (3 Porquinhos)

```bash
python ~/.claude/skills/ui-ux-pro-max/scripts/search.py \
  "family kids playful colorful warm" \
  --design-system
```

**Recomendações:**
- **Estilo**: Claymorphism ou Bento Grid colorido
- **Cores**: Rosa + amarelo + ciano + verde
- **Fonts**: Rounded fonts (Nunito, Quicksand), Inter
- **Tom**: Lúdico, alto contraste

## Componentes-chave do relatório

### Card de criativo
- **Imagem/vídeo** no topo (aspect 1:1 ou 4:5)
- **Badge de objetivo** sobreposto (COMPRAS/LEADS)
- **CPA principal** destacado (cor por performance)
- **Métricas compactas** em grid 3 cols
- **Funil de conversão** visual
- **Copy do anúncio** com gradient fade-out
- **Ações** (Ver no Ads Manager, Link destino)

### Header de perfil
- **Avatar circular** do Instagram (96px)
- **Gradient bg** usando cores extraídas
- **Stats agregadas** em chips translúcidos
- **Tag de gênero** acima do nome

### Filtros
- **Pills clicáveis** para objetivo, conta, etc
- **Sort dropdown** para reordenar por CPP/buy/spend
- **Estado ativo** em alto contraste

## CPP/CPL thresholds (cores)

```
EXCELLENT (verde):  CPP < R$10   | CPL < R$5
GOOD      (amarelo): CPP R$10-20 | CPL R$5-15
MID       (laranja): CPP R$20-40 | CPL R$15-40
BAD       (vermelho): CPP > R$40 | CPL > R$40
```

## Aspect ratios por placement

| Placement | Ratio | Tamanho |
|---|---|---|
| Feed FB/IG | 1:1 | 1080x1080 |
| Stories | 9:16 | 1080x1920 |
| Reels | 9:16 | 1080x1920 |
| In-stream Video | 16:9 | 1920x1080 |
| Right Column | 1.91:1 | 1200x628 |
| Marketplace | 1:1 | 1080x1080 |

## Tipos de criativos vencedores (insights gerais)

### Static images
- **Foto do artista** + texto "SHOW EM [CIDADE] - [DATA]"
- **Imagem de palco** com call-to-action visual ("INGRESSOS À VENDA")
- **Cartaz do show** completo

### Vídeos
- **Hook 3 segundos**: piada/momento engraçado do show
- **15-30s**: trecho com legenda + CTA
- **Bastidores / testemunhos**: maior conversão em LEADS

### Carrossel
- **3-5 slides**: setlist, datas, valores, estrutura
- **End card** com CTA forte

### Copy patterns

**Urgência:**
> "Restam apenas X dias para o show em [CIDADE]! Garanta seu ingresso antes que acabe."

**Social proof:**
> "Mais de X mil pessoas já assistiram. Agora é a sua vez."

**Curiosidade (Albani):**
> "O show que tá fazendo as pessoas dizerem: 'isso me fez chorar de rir e refletir ao mesmo tempo'"

**Desconto (lançamento):**
> "Pré-venda exclusiva: 40% OFF + escolha o seu lugar antes de todo mundo"
