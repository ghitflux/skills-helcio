"""Helpers para parsing/enriquecimento de criativos da Meta API."""


def get_action(actions, action_type):
    """Extrai valor de uma action específica."""
    if not actions:
        return 0
    val = next((a['value'] for a in actions if a.get('action_type') == action_type), 0)
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return 0


def parse_insights(d):
    """Extrai métricas de um registro de insights."""
    actions = d.get('actions', [])
    spend = float(d.get('spend', 0) or 0)
    impressions = int(d.get('impressions', 0) or 0)
    clicks = int(d.get('clicks', 0) or 0)
    purchases = get_action(actions, 'purchase')
    leads = get_action(actions, 'lead')
    atc = get_action(actions, 'add_to_cart')
    ic = get_action(actions, 'initiate_checkout')
    vc = get_action(actions, 'view_content')
    lpv = get_action(actions, 'landing_page_view')
    lc = get_action(actions, 'link_click')

    return {
        'spend': spend,
        'impressions': impressions,
        'reach': int(d.get('reach', 0) or 0),
        'frequency': float(d.get('frequency', 0) or 0),
        'clicks': clicks,
        'link_clicks': lc,
        'ctr': float(d.get('ctr', 0) or 0),
        'cpc': float(d.get('cpc', 0) or 0),
        'cpm': float(d.get('cpm', 0) or 0),
        'purchases': purchases,
        'leads': leads,
        'add_to_cart': atc,
        'initiate_checkout': ic,
        'view_content': vc,
        'landing_page_view': lpv,
        'cpp': (spend / purchases) if purchases else 0,
        'cpl': (spend / leads) if leads else 0,
        # CPA blended: usa purchase se houver, senão leads
        'cpa': (spend / purchases) if purchases else ((spend / leads) if leads else 0),
    }


def fetch_creative_details(ad_id):
    """Busca creative_id + detalhes do criativo de um ad."""
    from facebook_business.adobjects.ad import Ad
    from facebook_business.adobjects.adcreative import AdCreative

    ad = Ad(ad_id)
    ad_data = ad.api_get(fields=['creative', 'effective_status'])
    creative_id = ad_data.get('creative', {}).get('id')
    if not creative_id:
        return None

    creative = AdCreative(creative_id)
    cdata = creative.api_get(fields=[
        'name', 'thumbnail_url', 'image_url', 'image_hash',
        'object_story_spec', 'effective_object_story_id',
        'asset_feed_spec', 'body', 'title',
        'video_id', 'object_type', 'status',
    ])
    return dict(cdata)


def get_hd_image_url(account_id, image_hash):
    """Busca a URL original (HD) de uma imagem via image_hash."""
    if not image_hash:
        return None
    from facebook_business.adobjects.adaccount import AdAccount
    try:
        account = AdAccount(account_id)
        imgs = account.get_ad_images(
            params={'hashes': [image_hash]},
            fields=['url', 'url_128', 'permalink_url', 'width', 'height']
        )
        for img in imgs:
            d = dict(img)
            url = d.get('url') or d.get('permalink_url')
            if url:
                return {
                    'url': url,
                    'width': d.get('width'),
                    'height': d.get('height'),
                }
    except Exception as e:
        return {'error': str(e)}
    return None


def get_hd_video(video_id):
    """Busca informações HD de um vídeo (source mp4 + thumbnails)."""
    if not video_id:
        return None
    from facebook_business.adobjects.advideo import AdVideo
    try:
        video = AdVideo(video_id)
        vdata = video.api_get(fields=[
            'source', 'picture', 'thumbnails', 'title', 'description',
            'length', 'embed_html', 'permalink_url', 'created_time'
        ])
        d = dict(vdata)
        thumbnails = []
        if 'thumbnails' in d:
            thumbs = d.get('thumbnails', {})
            if isinstance(thumbs, dict):
                thumbs = thumbs.get('data', [])
            for t in thumbs:
                if isinstance(t, dict):
                    thumbnails.append(t.get('uri'))
        return {
            'source': d.get('source'),
            'picture': d.get('picture'),
            'thumbnails': thumbnails,
            'length': d.get('length'),
            'permalink_url': d.get('permalink_url'),
            'embed_html': d.get('embed_html'),
        }
    except Exception as e:
        return {'error': str(e)}


def get_ad_preview(ad_id, ad_format='DESKTOP_FEED_STANDARD'):
    """Gera link de preview do anúncio (iframe do Meta)."""
    from facebook_business.adobjects.ad import Ad
    try:
        ad = Ad(ad_id)
        previews = ad.get_previews(params={'ad_format': ad_format})
        for p in previews:
            d = dict(p)
            if d.get('body'):
                return d['body']
    except Exception as e:
        return None
    return None


def enrich_creative(account_id, ad_data):
    """Enriquece um registro de ad com mídia HD e preview link."""
    ad_id = ad_data.get('ad_id')
    if not ad_id:
        return ad_data

    creative = fetch_creative_details(ad_id)
    if not creative:
        ad_data['creative_error'] = 'no_creative'
        return ad_data

    ad_data['creative_id'] = creative.get('id')
    ad_data['creative_name'] = creative.get('name', '')
    ad_data['thumbnail_url'] = creative.get('thumbnail_url')
    ad_data['title'] = creative.get('title', '')
    ad_data['body'] = creative.get('body', '')
    ad_data['object_type'] = creative.get('object_type', '')

    # extrair de object_story_spec
    oss = creative.get('object_story_spec', {}) or {}
    link_data = oss.get('link_data', {}) or {}
    video_data = oss.get('video_data', {}) or {}

    image_hash = (
        creative.get('image_hash') or
        link_data.get('image_hash') or
        video_data.get('image_hash')
    )
    video_id = creative.get('video_id') or video_data.get('video_id')

    # também pode estar no asset_feed_spec
    afs = creative.get('asset_feed_spec', {}) or {}
    if not image_hash and afs.get('images'):
        first_img = afs['images'][0] if afs['images'] else {}
        image_hash = first_img.get('hash')
    if not video_id and afs.get('videos'):
        first_vid = afs['videos'][0] if afs['videos'] else {}
        video_id = first_vid.get('video_id')

    # copy
    if not ad_data['body']:
        ad_data['body'] = link_data.get('message', '') or video_data.get('message', '')
    if not ad_data['title']:
        ad_data['title'] = link_data.get('name', '') or video_data.get('title', '')

    # CTA
    cta = link_data.get('call_to_action', {}) or video_data.get('call_to_action', {})
    ad_data['cta_type'] = cta.get('type', '') if cta else ''

    # link destino
    ad_data['link_url'] = link_data.get('link', '')

    # Buscar mídia HD
    ad_data['image_hash'] = image_hash
    ad_data['video_id'] = video_id

    if image_hash:
        hd = get_hd_image_url(account_id, image_hash)
        if hd and 'url' in hd:
            ad_data['hd_image_url'] = hd['url']
            ad_data['image_width'] = hd.get('width')
            ad_data['image_height'] = hd.get('height')

    if video_id:
        vdata = get_hd_video(video_id)
        if vdata and 'source' in vdata:
            ad_data['hd_video_source'] = vdata.get('source')
            ad_data['hd_video_picture'] = vdata.get('picture')
            ad_data['hd_video_permalink'] = vdata.get('permalink_url')
            ad_data['hd_video_length'] = vdata.get('length')
            ad_data['hd_video_thumbs'] = vdata.get('thumbnails', [])

    # Preview do anúncio
    preview_iframe = get_ad_preview(ad_id, 'DESKTOP_FEED_STANDARD')
    if preview_iframe:
        ad_data['preview_iframe_html'] = preview_iframe

    # Link direto pro Ads Manager
    ad_data['ads_manager_url'] = (
        f"https://business.facebook.com/adsmanager/manage/ads?act={account_id.replace('act_','')}"
        f"&selected_ad_ids={ad_id}"
    )

    return ad_data
