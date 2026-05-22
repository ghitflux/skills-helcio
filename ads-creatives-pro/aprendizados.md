# Aprendizados — Ads Creatives Pro

Regras aprendidas durante uso. O Claude DEVE ler este arquivo antes de gerar relatórios.

---

### 2026-05-22 — Nonstop: LC vs PP é origem de orçamento, não estratégia
**Regra:** Para o cliente Nonstop, contas "Linha de Crédito" (LC) e "Pré-Pago" (PP/BOLETO) NÃO são uma escolha estratégica — são apenas distinção de origem do orçamento:
- LC = orçamento da Nonstop
- PP/BOLETO = orçamento dos produtores parceiros
**Contexto:** Em análise anterior sugeri "migrar budget de LC para PP porque CPP é menor". Foi corrigido — não dá pra mover dinheiro entre contas porque vem de fontes diferentes. Comparar performance OK, mas não recomendar migração.

### 2026-05-22 — Encoding de emojis no Windows quebra json.dump em stdout
**Regra:** Ao printar JSON com strings que podem conter emojis (👉, 🔥, etc) em Windows com cp1252, sempre salvar em arquivo via `json.dump(f, ..., ensure_ascii=False)` e nunca usar `print(json.dumps(...))`.
**Contexto:** Body de anúncios do Albani/Whindersson contém emojis que quebram print no PowerShell.

### 2026-05-22 — image_hash dá acesso a versão HD; thumbnail_url é 64x64
**Regra:** Para mostrar criativos em boa resolução, sempre buscar `image_hash` no creative e fazer call separado para `/act_X/adimages?hashes=[HASH]` que retorna a `url` em resolução original (1080x1080+). Thumbnail_url default é apenas 64x64.
**Contexto:** Primeira versão da galeria mostrava thumbs pequenas pixeladas no card grande.

### 2026-05-22 — Vídeos não tem image_url, tem video_id + source URL
**Regra:** Quando creative tem video_id (não image_hash), buscar `/video_id?fields=source,picture,thumbnails` que retorna URL MP4 streamable + thumbnail HD. Embedar via `<video controls poster="..."><source src="..." type="video/mp4"></video>`.
**Contexto:** Inicialmente vídeos apareciam como imagem estática (só thumb), não eram playable.

### 2026-05-22 — Token URLs do CDN do Meta expiram em ~6-24h
**Regra:** URLs assinadas do `scontent.fbcdn.net` para imagens HD e do `video.facebook.com` para vídeos expiram entre 6h-24h. Para relatórios que serão consultados por mais tempo, ou (a) baixar mídia local, ou (b) avisar usuário pra regenerar.
**Contexto:** Galerias geradas há mais de 1 dia tinham todas as imagens quebradas.

### 2026-05-22 — Separar CPA por objetivo da campanha
**Regra:** Não usar um único "CPA" genérico. Para campanhas OUTCOME_SALES mostrar **CPP** (cost per purchase), para OUTCOME_LEADS mostrar **CPL** (cost per lead), para OUTCOME_TRAFFIC mostrar **CPC**. Isso muda a decisão de budget — leads não geram receita direta mas alimentam funil.
**Contexto:** Pedido específico do cliente Nonstop: queriam ver métricas separadas por objetivo pra decisão de alocação de verba.

### 2026-05-22 — Auto-extrair brand do Instagram quando disponível
**Regra:** Se o perfil tem `instagram` cadastrado, antes de gerar relatório, tentar extrair brand via API. Fallback para paleta default baseada em gênero (`stand-up` → roxo/rosa, `cristão` → azul/dourado, `infantil` → rosa/amarelo).
**Contexto:** Cliente pediu pra usar identidade visual do artista nos relatórios. Auto-extração via Instagram avatar evita configuração manual repetitiva.

### 2026-05-22 — Convenção de adsets Nonstop: F.01-F.03 e Q.01
**Contexto sobre a Nonstop (não é regra, é conhecimento de domínio):**
- **Q.01** = warm/retargeting (engajamento 180-365D + listas + VV75% + followers + saves) — geralmente o melhor CPP
- **F.01** = frio LAL (lookalike de compradores ou video viewers)
- **F.02** = frio interesses (combo de interesses empilhados)
- **F.03** = frio Advantage+ ou geolocalizado puro
Aplicar como labels/badges nos cards quando o adset name contém esses padrões.

### 2026-05-22 — Vídeos: sempre incluir poster (thumbnail) na tag video
**Regra:** Ao gerar `<video>` HTML5, sempre setar `poster="<thumbnail_url>"` e `preload="metadata"`. Sem poster, o vídeo aparece preto até o usuário clicar play. Sem preload=metadata, o navegador não baixa nada e o player aparece sem dimensão.
**Contexto:** Primeira versão da galeria com vídeos mostrava retângulos pretos.
