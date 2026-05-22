# Meta Ads — Campos de Criativos (Referência)

Campos disponíveis na API de criativos. Lê antes de modificar `creatives.py`.

## AdCreative endpoint

`GET /<creative_id>?fields=...`

### Campos básicos

| Campo | Tipo | Descrição |
|---|---|---|
| `id` | string | ID do criativo |
| `name` | string | Nome interno |
| `status` | enum | ACTIVE, DELETED, IN_PROCESS, WITH_ISSUES |
| `object_type` | enum | PHOTO, VIDEO, SHARE, STATUS, etc |

### Mídia

| Campo | Tipo | Descrição |
|---|---|---|
| `thumbnail_url` | string | URL thumb 64x64 (sempre retorna) |
| `image_url` | string | URL imagem (nem sempre disponível) |
| `image_hash` | string | Hash da imagem na biblioteca |
| `video_id` | string | ID do vídeo associado |
| `image_crops` | object | Crops por placement |

### Conteúdo

| Campo | Tipo | Descrição |
|---|---|---|
| `body` | string | Texto principal do anúncio |
| `title` | string | Título / headline |
| `url_tags` | string | UTM params |

### Estrutura completa do criativo

| Campo | Descrição |
|---|---|
| `object_story_spec` | Especificação do conteúdo (link_data, video_data, photo_data) |
| `effective_object_story_id` | ID do post Facebook (PAGE_ID_POST_ID) |
| `asset_feed_spec` | Feed dinâmico (múltiplas imagens/vídeos/textos) |

### Object Story Spec — sub-estruturas

#### link_data
```json
{
  "link": "https://...",
  "message": "Texto principal",
  "name": "Título",
  "description": "Descrição abaixo do título",
  "image_hash": "abc123",
  "picture": "https://...",  // URL da imagem
  "call_to_action": {
    "type": "LEARN_MORE",
    "value": {"link": "..."}
  },
  "child_attachments": [...]  // Para carrossel
}
```

#### video_data
```json
{
  "video_id": "12345",
  "title": "...",
  "message": "...",
  "image_url": "https://...",
  "image_hash": "...",
  "call_to_action": {...}
}
```

### Asset Feed Spec (Advantage+ Creative)

```json
{
  "images": [{"hash": "abc", "url": "..."}],
  "videos": [{"video_id": "123", "thumbnail_url": "..."}],
  "bodies": [{"text": "..."}],
  "titles": [{"text": "..."}],
  "descriptions": [{"text": "..."}],
  "link_urls": [{"website_url": "..."}],
  "call_to_action_types": ["LEARN_MORE"]
}
```

## AdImage endpoint (resolução original)

`GET /act_<account>/adimages?hashes=['HASH']&fields=url,permalink_url,width,height`

| Campo | Descrição |
|---|---|
| `hash` | Hash da imagem |
| `url` | URL original (alta resolução) |
| `permalink_url` | URL permanente |
| `width`, `height` | Dimensões |
| `status` | active/deleted |
| `file_name` | Nome original |

## AdVideo endpoint (vídeos HD)

`GET /<video_id>?fields=source,picture,thumbnails,length,permalink_url,embed_html`

| Campo | Descrição |
|---|---|
| `source` | URL MP4 streamável (link direto) |
| `picture` | Thumbnail principal |
| `thumbnails` | Array de thumbnails em vários tempos |
| `length` | Duração em segundos |
| `embed_html` | HTML pra embed |
| `permalink_url` | URL pública no Facebook |
| `created_time` | Quando foi upado |

## Preview de Anúncio

`GET /<ad_id>/previews?ad_format=DESKTOP_FEED_STANDARD`

Formatos disponíveis:
- `DESKTOP_FEED_STANDARD` - feed FB desktop
- `MOBILE_FEED_STANDARD` - feed FB mobile
- `INSTAGRAM_STANDARD` - feed IG
- `INSTAGRAM_STORY` - stories IG
- `INSTAGRAM_REELS` - reels IG
- `FACEBOOK_STORY_MOBILE` - stories FB
- `AUDIENCE_NETWORK_INSTREAM_VIDEO` - vídeo in-stream
- `MESSENGER_MOBILE_INBOX_MEDIA` - messenger

Retorna iframe HTML que renderiza o anúncio como ele aparece no feed.

## CTA Types (call_to_action.type)

Mais comuns:
- `LEARN_MORE` - "Saiba mais"
- `SHOP_NOW` - "Comprar agora"
- `SIGN_UP` - "Cadastre-se"
- `BOOK_TRAVEL` - "Reservar"
- `DOWNLOAD` - "Baixar"
- `GET_OFFER` - "Aproveitar"
- `LISTEN_NOW` - "Ouvir agora"
- `WATCH_MORE` - "Assistir mais"
- `CONTACT_US` - "Fale conosco"
- `WHATSAPP_MESSAGE` - "Enviar mensagem"
- `GET_QUOTE` - "Solicitar orçamento"

## Insights Actions (eventos rastreados)

| action_type | Significado |
|---|---|
| `purchase` | Compra |
| `web_in_store_purchase` | Compra in-store via web |
| `lead` | Lead capturado |
| `complete_registration` | Cadastro completo |
| `add_to_cart` | Add to cart |
| `initiate_checkout` | Iniciou checkout |
| `add_payment_info` | Adicionou método de pagamento |
| `view_content` | Visualizou conteúdo |
| `landing_page_view` | LPV |
| `link_click` | Clique no link |
| `page_engagement` | Engajamento na página |
| `post_engagement` | Engajamento no post |
| `post_reaction` | Reaction |
| `comment` | Comentário |
| `post_save` | Salvou post |
| `video_view` | Visualização de vídeo |
| `onsite_conversion.messaging_conversation_started_7d` | Conversa iniciada |

## Video metrics

- `video_p25_watched_actions` - 25% assistido
- `video_p50_watched_actions` - 50% assistido
- `video_p75_watched_actions` - 75% assistido
- `video_p100_watched_actions` - vídeo completo
- `video_play_actions` - plays
- `video_thruplay_watched_actions` - thruplay (15s ou completo)

## Custos por ação (cost_per_action_type)

Estrutura similar a `actions`, com `value` representando o custo (não o número de ações).

## Limites e Boas Práticas

- **Rate limit**: ~200 chamadas/hora por user token. Considera usar ad_id em lotes
- **Cache**: imagens HD podem ser cacheadas localmente (URL expira em ~24h)
- **Vídeos**: o `source` URL é assinado e expira em ~6h
- **Preview iframe**: expira em ~24h, regenerar quando necessário
- **Não usar emojis** nos nomes ao gravar JSON (encoding cp1252 do Windows quebra)
