#!/usr/bin/env python3
"""
Ads Creatives Pro - Gera relatório HTML visual com galeria de criativos.

Recebe 1+ perfis e gera HTML self-contained com:
- Galeria de criativos (imagens HD / vídeo HTML5)
- Métricas detalhadas por criativo (CTR, CPP, CPL, CPA, compras, leads)
- Filtros por artista, objetivo (LEADS/COMPRAS), conta (LC/PP/BOLETO)
- Preview do anúncio (iframe ou link Ads Manager)
- Identidade visual do artista (cores extraídas do Instagram)
"""
import argparse
import json
import sys
import os
import html
from pathlib import Path
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.api import load_clientes_yaml, data_dir


def load_profile_data(client, profile, since, until):
    """Carrega JSON de criativos do disco."""
    period_str = f"{since.replace('-','')}_{until.replace('-','')}"
    path = data_dir(client) / f"{profile}_{period_str}.json"
    if not path.exists():
        print(f"   [!] dados não encontrados: {path}")
        print(f"     Rode: python fetch_creatives.py fetch --client {client} --profile {profile} --since {since} --until {until}")
        return None
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def is_video(ad):
    return bool(ad.get('hd_video_source') or ad.get('video_id'))


def classify_objective(obj_str):
    """Mapeia objetivos da Meta para categorias visuais."""
    obj = (obj_str or '').upper()
    if 'SALE' in obj or 'PURCHASE' in obj or 'CONVERSION' in obj:
        return 'COMPRAS'
    if 'LEAD' in obj:
        return 'LEADS'
    if 'TRAFFIC' in obj or 'LINK_CLICK' in obj:
        return 'TRAFFIC'
    if 'AWARENESS' in obj or 'REACH' in obj:
        return 'AWARENESS'
    if 'ENGAGEMENT' in obj:
        return 'ENGAGEMENT'
    return obj.replace('OUTCOME_', '') or 'OUTROS'


def cpa_for_objective(ad, obj_cat):
    """Retorna métricas de custo principais por objetivo.
    Returns lista de tuplas (label, value, description) - ordenadas por prioridade."""
    cpp = ad.get('cpp', 0)
    cpl = ad.get('cpl', 0)
    cpc = ad.get('cpc', 0)
    purchases = ad.get('purchases', 0)
    leads = ad.get('leads', 0)

    metrics = []
    if obj_cat == 'COMPRAS':
        # Principal: CPP
        metrics.append(('CPP', cpp, 'Custo/Compra'))
        # Se gerou leads também, mostrar CPL
        if leads > 0:
            metrics.append(('CPL', cpl, 'Custo/Lead'))
    elif obj_cat == 'LEADS':
        # Principal: CPL
        metrics.append(('CPL', cpl, 'Custo/Lead'))
        # Se gerou compras (mesmo otimizando para lead), mostrar CPP
        if purchases > 0:
            metrics.append(('CPP', cpp, 'Custo/Compra'))
    elif obj_cat == 'TRAFFIC':
        metrics.append(('CPC', cpc, 'Custo/Clique'))
        if purchases > 0:
            metrics.append(('CPP', cpp, 'Custo/Compra'))
    else:
        metrics.append(('CPA', ad.get('cpa', 0), 'Custo/Ação'))
    return metrics


def cpp_class(val):
    if val == 0:
        return 'pill-na'
    if val < 10:
        return 'pill-excellent'
    if val < 20:
        return 'pill-good'
    if val < 40:
        return 'pill-mid'
    return 'pill-bad'


def cpl_class(val):
    if val == 0:
        return 'pill-na'
    if val < 5:
        return 'pill-excellent'
    if val < 15:
        return 'pill-good'
    if val < 40:
        return 'pill-mid'
    return 'pill-bad'


def render_card(ad, profile, accent_color):
    """Renderiza um card de criativo."""
    name = html.escape((ad.get('ad_name') or '?')[:70])
    campaign = html.escape((ad.get('campaign_name') or '')[:90])
    adset = html.escape((ad.get('adset_name') or '')[:70])
    title = html.escape((ad.get('title') or '')[:100])
    body = html.escape((ad.get('body') or '')[:400])
    cta = html.escape(ad.get('cta_type') or '')
    link_url = ad.get('link_url') or ''
    ads_manager_url = ad.get('ads_manager_url') or ''

    obj_cat = classify_objective(ad.get('objective', ''))
    obj_class = f'obj-{obj_cat.lower()}'

    cpa_metrics = cpa_for_objective(ad, obj_cat)
    spend = ad.get('spend', 0)
    purchases = ad.get('purchases', 0)
    leads = ad.get('leads', 0)
    ctr = ad.get('ctr', 0)
    cpc = ad.get('cpc', 0)
    impressions = ad.get('impressions', 0)
    cpp = ad.get('cpp', 0)
    cpl = ad.get('cpl', 0)
    atc = ad.get('add_to_cart', 0)
    ic = ad.get('initiate_checkout', 0)
    lpv = ad.get('landing_page_view', 0)

    conta_tipo = ad.get('conta_tipo', '')
    tipo_class = {
        'PP': 'tipo-pp', 'LC': 'tipo-lc', 'BOLETO': 'tipo-bol'
    }.get(conta_tipo, 'tipo-other')

    # Mídia: vídeo HTML5 se tiver source, senão imagem HD, senão thumbnail
    video_source = ad.get('hd_video_source')
    video_thumb = ad.get('hd_video_picture')
    hd_img = ad.get('hd_image_url')
    thumb_url = ad.get('thumbnail_url')
    main_url = hd_img or video_thumb or thumb_url or ''

    if video_source:
        media_html = f'''
        <div class="media-wrap video">
          <video controls preload="metadata" poster="{html.escape(video_thumb or thumb_url or '')}">
            <source src="{html.escape(video_source)}" type="video/mp4">
          </video>
          <span class="media-badge">VIDEO</span>
        </div>'''
    elif main_url:
        media_html = f'''
        <div class="media-wrap image">
          <img src="{html.escape(main_url)}" alt="{name}" loading="lazy" onerror="this.parentElement.classList.add('broken')">
        </div>'''
    else:
        media_html = '<div class="media-wrap broken"></div>'

    # CTA badges
    badges = []
    if cta:
        badges.append(f'<span class="badge badge-cta">{cta}</span>')
    badges.append(f'<span class="badge badge-obj {obj_class}">{obj_cat}</span>')
    if conta_tipo:
        badges.append(f'<span class="badge badge-tipo {tipo_class}">{conta_tipo}</span>')

    # Preview iframe (se disponível)
    preview_btn = ''
    if ads_manager_url:
        preview_btn = f'''<a href="{html.escape(ads_manager_url)}" target="_blank" rel="noopener" class="btn-preview">↗ Ver no Ads Manager</a>'''
    if link_url:
        preview_btn += f'''<a href="{html.escape(link_url)}" target="_blank" rel="noopener" class="btn-preview btn-link">↗ Link destino</a>'''

    body_section = f'<div class="card-body">{body}</div>' if body else ''
    title_section = f'<div class="card-title">{title}</div>' if title else ''

    # Renderizar múltiplas pílulas de custo (CPP + CPL quando ambos existem)
    cost_pills_html = ''
    for label, val, desc in cpa_metrics:
        pill_class = cpp_class(val) if label == 'CPP' else (cpl_class(val) if label == 'CPL' else 'pill-na')
        cost_pills_html += f'''
          <div class="cost-pill {pill_class}" title="{desc}">
            <span class="cp-label">{label}</span>
            <span class="cp-val">R${val:.2f}</span>
          </div>'''

    return f'''
    <article class="creative-card" data-objetivo="{obj_cat}" data-tipo="{conta_tipo}" data-cpp="{cpp:.2f}" data-buy="{purchases}">
      {media_html}
      <div class="card-meta-row">
        {''.join(badges)}
        <div class="card-costs">
          {cost_pills_html}
        </div>
      </div>
      <div class="card-content">
        <div class="card-name">{name}</div>
        {title_section}
        <div class="card-metrics">
          <div class="metric"><span class="m-label">Spend</span><span class="m-val">R${spend:,.0f}</span></div>
          <div class="metric"><span class="m-label">Compras</span><span class="m-val">{purchases}</span></div>
          <div class="metric"><span class="m-label">Leads</span><span class="m-val">{leads}</span></div>
          <div class="metric"><span class="m-label">CTR</span><span class="m-val">{ctr:.2f}%</span></div>
          <div class="metric"><span class="m-label">CPC</span><span class="m-val">R${cpc:.2f}</span></div>
          <div class="metric"><span class="m-label">Imp.</span><span class="m-val">{impressions:,}</span></div>
        </div>
        <div class="card-funnel">
          <div class="funnel-step"><span class="fs-num">{impressions:,}</span><span class="fs-lbl">imp</span></div>
          <span class="fs-arrow">→</span>
          <div class="funnel-step"><span class="fs-num">{lpv:,}</span><span class="fs-lbl">LPV</span></div>
          <span class="fs-arrow">→</span>
          <div class="funnel-step"><span class="fs-num">{atc:,}</span><span class="fs-lbl">ATC</span></div>
          <span class="fs-arrow">→</span>
          <div class="funnel-step"><span class="fs-num">{ic:,}</span><span class="fs-lbl">CHK</span></div>
          <span class="fs-arrow">→</span>
          <div class="funnel-step buy"><span class="fs-num">{purchases:,}</span><span class="fs-lbl">BUY</span></div>
        </div>
        {body_section}
        <div class="card-meta-info">
          <div class="meta-row"><span class="meta-key">Campanha:</span> {campaign}</div>
          <div class="meta-row"><span class="meta-key">Conjunto:</span> {adset}</div>
        </div>
        <div class="card-actions">
          {preview_btn}
        </div>
      </div>
    </article>
    '''


def render_profile_section(profile_data, client_brand, fresh_brand=None):
    """Renderiza uma seção de um perfil/artista."""
    profile = profile_data['profile_data']
    ads = profile_data.get('ads', [])
    # Usa brand fresh do clientes.yaml se fornecida, senão do snapshot
    brand = (fresh_brand if fresh_brand else profile.get('brand', {})) or {}
    color_p = brand.get('color_primary') or '#8B5CF6'
    color_s = brand.get('color_secondary') or '#EC4899'
    avatar = brand.get('avatar_url') or ''
    name = profile.get('nome', '?')
    show = profile.get('show', '')
    instagram = profile.get('instagram', '')
    bio = brand.get('bio', '')

    total_spend = sum(a.get('spend', 0) for a in ads)
    total_buy = sum(a.get('purchases', 0) for a in ads)
    total_lead = sum(a.get('leads', 0) for a in ads)
    cpp_avg = total_spend / total_buy if total_buy else 0
    cpl_avg = total_spend / total_lead if total_lead else 0
    best_cpp = min((a.get('cpp', 999) for a in ads if a.get('cpp', 0) > 0), default=0)

    cards_html = ''.join(render_card(a, profile, color_p) for a in ads)

    avatar_html = f'<img src="{html.escape(avatar)}" alt="{name}" class="profile-avatar">' if avatar else f'<div class="profile-avatar placeholder">{name[0]}</div>'

    return f'''
    <section class="profile-section" data-profile="{profile['slug']}" style="--brand-primary:{color_p};--brand-secondary:{color_s}">
      <div class="profile-header">
        {avatar_html}
        <div class="profile-info">
          <div class="profile-tag">{html.escape(profile.get('genero', 'Artista'))}</div>
          <h2 class="profile-name">{html.escape(name)}</h2>
          <div class="profile-show">{html.escape(show)}</div>
          <div class="profile-meta">
            {f'<span class="profile-ig">{html.escape(instagram)}</span>' if instagram else ''}
            {f'<span class="profile-bio">{html.escape(bio[:120])}</span>' if bio else ''}
          </div>
        </div>
        <div class="profile-stats">
          <div class="pstat"><span class="pstat-val">R${total_spend:,.0f}</span><span class="pstat-lbl">Investido</span></div>
          <div class="pstat"><span class="pstat-val">{total_buy:,}</span><span class="pstat-lbl">Compras</span></div>
          <div class="pstat"><span class="pstat-val">{total_lead:,}</span><span class="pstat-lbl">Leads</span></div>
          <div class="pstat"><span class="pstat-val">R${cpp_avg:.2f}</span><span class="pstat-lbl">CPP médio</span></div>
        </div>
      </div>
      <div class="creatives-grid">
        {cards_html}
      </div>
    </section>
    '''


def get_fresh_brand(client_data, profile_slug):
    """Pega o brand atual do clientes.yaml para um perfil."""
    for p in client_data.get('perfis', []):
        if p.get('slug') == profile_slug:
            return p.get('brand', {})
    return {}


def render_html(client_data, profile_datas, period, output_path):
    """Gera o HTML completo do relatório."""
    cli_nome = client_data.get('nome', '?')
    cli_cor = client_data.get('cor_principal', '#0a0a0f')
    logo_url = client_data.get('logo_url', '')

    sections_html = ''.join(
        render_profile_section(pd, client_data, get_fresh_brand(client_data, pd['profile_data']['slug']))
        for pd in profile_datas
    )

    # Build filter options
    objetivos_set = set()
    tipos_set = set()
    for pd in profile_datas:
        for ad in pd.get('ads', []):
            obj = classify_objective(ad.get('objective', ''))
            if obj:
                objetivos_set.add(obj)
            tipo = ad.get('conta_tipo', '')
            if tipo:
                tipos_set.add(tipo)

    obj_filter_btns = ''.join(
        f'<button class="filter-btn" data-filter="objetivo" data-value="{o}" onclick="toggleFilter(this)">{o}</button>'
        for o in sorted(objetivos_set)
    )
    tipo_filter_btns = ''.join(
        f'<button class="filter-btn" data-filter="tipo" data-value="{t}" onclick="toggleFilter(this)">{t}</button>'
        for t in sorted(tipos_set)
    )

    # totais globais
    total_ads = sum(len(pd.get('ads', [])) for pd in profile_datas)
    total_spend = sum(sum(a.get('spend', 0) for a in pd.get('ads', [])) for pd in profile_datas)
    total_buy = sum(sum(a.get('purchases', 0) for a in pd.get('ads', [])) for pd in profile_datas)
    total_lead = sum(sum(a.get('leads', 0) for a in pd.get('ads', [])) for pd in profile_datas)

    logo_html = f'<img src="{html.escape(logo_url)}" alt="{cli_nome}" class="header-logo-img">' if logo_url else f'<div class="header-logo-text">{cli_nome[0]}</div>'

    profile_nav = ''.join(
        f'<a href="#profile-{pd["profile_data"]["slug"]}" class="profile-nav-btn" data-profile="{pd["profile_data"]["slug"]}">{html.escape(pd["profile_data"]["nome"])}</a>'
        for pd in profile_datas
    )

    html_out = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(cli_nome)} · Criativos Top Performers · {period}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Fira+Code:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root {{
  --bg: #07070d;
  --bg-card: rgba(255,255,255,0.04);
  --bg-card-hover: rgba(255,255,255,0.06);
  --border: rgba(255,255,255,0.08);
  --border-hover: rgba(255,255,255,0.16);
  --text: #f1f5f9;
  --text-muted: #94a3b8;
  --text-dim: #64748b;
  --green: #10b981; --yellow: #f59e0b; --red: #ef4444; --blue: #3b82f6;
  --green-bg: rgba(16,185,129,0.12); --yellow-bg: rgba(245,158,11,0.12);
  --red-bg: rgba(239,68,68,0.12); --blue-bg: rgba(59,130,246,0.12);
  --client-color: {cli_cor};
  --radius: 14px; --radius-sm: 8px;
}}
*,*::before,*::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ scroll-behavior: smooth; }}
body {{
  background: var(--bg);
  color: var(--text);
  font-family: 'Inter', sans-serif;
  font-size: 14px;
  line-height: 1.5;
  min-height: 100vh;
  -webkit-font-smoothing: antialiased;
}}
body::before {{
  content: ''; position: fixed; inset: 0; pointer-events: none; z-index: 0;
  background-image:
    radial-gradient(ellipse 80% 50% at 20% 10%, rgba(139,92,246,0.06) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 80% 80%, rgba(59,130,246,0.05) 0%, transparent 60%);
}}
.container {{ max-width: 1600px; margin: 0 auto; padding: 0 24px; position: relative; z-index: 1; }}

header {{
  padding: 32px 0 20px;
  border-bottom: 1px solid var(--border);
  background: linear-gradient(180deg, rgba(7,7,13,0.95) 0%, transparent 100%);
  position: sticky; top: 0; z-index: 100;
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
}}
.header-inner {{ display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 16px; }}
.header-brand {{ display: flex; align-items: center; gap: 14px; }}
.header-logo-img {{ width: 48px; height: 48px; border-radius: 12px; object-fit: contain; background: white; padding: 4px; }}
.header-logo-text {{
  width: 48px; height: 48px;
  background: linear-gradient(135deg, #8B5CF6, #3B82F6, #F59E0B);
  border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  font-weight: 900; font-size: 22px;
  box-shadow: 0 0 30px rgba(139,92,246,0.3);
}}
.header-title h1 {{ font-size: 20px; font-weight: 800; letter-spacing: -0.3px; }}
.header-title p {{ font-size: 13px; color: var(--text-muted); margin-top: 2px; }}
.period-badge {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 100px; padding: 6px 16px;
  font-size: 12px; color: var(--text-muted);
  font-family: 'Fira Code', monospace;
}}

.profile-nav {{ display: flex; gap: 6px; padding: 16px 0 0; overflow-x: auto; }}
.profile-nav-btn {{
  text-decoration: none; color: var(--text-muted);
  font-size: 13px; padding: 6px 14px; border-radius: 100px;
  background: var(--bg-card); border: 1px solid var(--border);
  transition: all 0.2s; white-space: nowrap; font-weight: 500;
}}
.profile-nav-btn:hover {{ color: var(--text); background: var(--bg-card-hover); }}

.global-stats {{
  display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 12px; padding: 24px 0;
}}
.gstat {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 16px 20px;
}}
.gstat-label {{ font-size: 11px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 6px; }}
.gstat-value {{ font-size: 22px; font-weight: 800; font-family: 'Fira Code', monospace; letter-spacing: -0.5px; }}

.filters-bar {{ display: flex; gap: 12px; flex-wrap: wrap; padding: 16px 0; align-items: center; border-top: 1px solid var(--border); }}
.filter-group {{ display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }}
.filter-label {{ font-size: 11px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 1px; margin-right: 4px; font-weight: 600; }}
.filter-btn {{
  background: var(--bg-card); border: 1px solid var(--border);
  color: var(--text-muted); padding: 5px 12px; border-radius: 100px;
  font-size: 12px; cursor: pointer; font-family: inherit; transition: all 0.2s;
}}
.filter-btn:hover {{ background: var(--bg-card-hover); color: var(--text); }}
.filter-btn.active {{ background: var(--text); color: var(--bg); font-weight: 700; border-color: var(--text); }}

.legend-bar {{
  display: flex; gap: 18px; padding: 14px 18px; flex-wrap: wrap;
  background: rgba(255,255,255,0.025); border: 1px solid var(--border);
  border-radius: 10px; margin: 16px 0;
  font-size: 12px; color: var(--text-muted); align-items: center;
}}
.legend-item {{ display: inline-flex; align-items: center; }}
.legend-item strong {{ color: var(--text); margin-right: 4px; font-family: 'Fira Code', monospace; font-weight: 700; }}
.legend-info {{ margin-left: auto; font-style: italic; color: var(--text-dim); font-size: 11px; }}

.sort-select {{
  background: var(--bg-card); border: 1px solid var(--border);
  color: var(--text); padding: 6px 12px; border-radius: 8px;
  font-size: 13px; font-family: inherit; cursor: pointer;
}}

.profile-section {{
  margin: 40px 0;
  padding: 28px 0;
  border-top: 1px solid var(--border);
  scroll-margin-top: 100px;
}}
.profile-section:first-of-type {{ border-top: none; }}

.profile-header {{
  display: flex; gap: 24px; align-items: center;
  padding: 24px;
  background: linear-gradient(135deg, var(--brand-primary, #8B5CF6) 0%, var(--brand-secondary, #EC4899) 100%);
  border-radius: var(--radius);
  margin-bottom: 24px;
  position: relative;
  overflow: hidden;
}}
.profile-header::before {{
  content: ''; position: absolute; inset: 0;
  background: rgba(7,7,13,0.7);
  backdrop-filter: blur(0px);
}}
.profile-header > * {{ position: relative; z-index: 1; }}
.profile-avatar {{
  width: 96px; height: 96px; border-radius: 50%;
  border: 3px solid rgba(255,255,255,0.2);
  object-fit: cover;
  box-shadow: 0 8px 24px rgba(0,0,0,0.4);
}}
.profile-avatar.placeholder {{
  background: linear-gradient(135deg, var(--brand-primary), var(--brand-secondary));
  display: flex; align-items: center; justify-content: center;
  font-size: 36px; font-weight: 900; color: white;
}}
.profile-info {{ flex: 1; }}
.profile-tag {{
  display: inline-block; font-size: 10px; font-weight: 700;
  background: rgba(255,255,255,0.15); padding: 3px 10px;
  border-radius: 100px; letter-spacing: 1px;
  text-transform: uppercase; margin-bottom: 8px;
}}
.profile-name {{ font-size: 28px; font-weight: 900; letter-spacing: -1px; margin-bottom: 2px; }}
.profile-show {{ font-size: 14px; color: rgba(255,255,255,0.8); font-style: italic; }}
.profile-meta {{ margin-top: 8px; display: flex; gap: 12px; font-size: 12px; color: rgba(255,255,255,0.7); flex-wrap: wrap; }}
.profile-stats {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
.pstat {{
  background: rgba(255,255,255,0.1); backdrop-filter: blur(10px);
  padding: 10px 16px; border-radius: 10px;
  border: 1px solid rgba(255,255,255,0.1);
  display: flex; flex-direction: column; min-width: 110px;
}}
.pstat-val {{ font-size: 18px; font-weight: 800; font-family: 'Fira Code', monospace; }}
.pstat-lbl {{ font-size: 10px; color: rgba(255,255,255,0.7); text-transform: uppercase; letter-spacing: 0.8px; margin-top: 2px; }}

.creatives-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
  gap: 16px;
}}

.creative-card {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: var(--radius); overflow: hidden;
  transition: all 0.2s;
  display: flex; flex-direction: column;
}}
.creative-card:hover {{
  transform: translateY(-3px);
  border-color: var(--border-hover);
  box-shadow: 0 12px 32px rgba(0,0,0,0.4);
}}
.creative-card.hidden {{ display: none; }}

.media-wrap {{
  position: relative; width: 100%; aspect-ratio: 1/1;
  background: #1a1a2a; overflow: hidden;
  display: flex; align-items: center; justify-content: center;
}}
.media-wrap img, .media-wrap video {{ width: 100%; height: 100%; object-fit: cover; }}
.media-wrap.video video {{ background: black; }}
.media-wrap.broken::after {{
  content: 'mídia indisponível'; position: absolute; inset: 0;
  display: flex; align-items: center; justify-content: center;
  font-size: 12px; color: var(--text-dim);
}}
.media-badge {{
  position: absolute; top: 10px; left: 10px;
  background: rgba(0,0,0,0.75); color: white;
  font-size: 10px; font-weight: 700;
  padding: 4px 10px; border-radius: 6px; letter-spacing: 1px;
}}

.card-meta-row {{
  display: flex; align-items: center; gap: 6px;
  padding: 10px 14px;
  border-bottom: 1px solid var(--border);
  flex-wrap: wrap;
}}
.badge {{
  font-size: 10px; font-weight: 700;
  padding: 3px 8px; border-radius: 6px;
  letter-spacing: 0.5px;
}}
.badge-cta {{ background: var(--blue-bg); color: #93c5fd; }}
.badge-obj.obj-compras {{ background: var(--green-bg); color: #6ee7b7; }}
.badge-obj.obj-leads {{ background: var(--yellow-bg); color: #fcd34d; }}
.badge-obj.obj-traffic {{ background: var(--blue-bg); color: #93c5fd; }}
.badge-obj.obj-awareness {{ background: rgba(139,92,246,0.15); color: #c4b5fd; }}
.badge-obj.obj-engagement {{ background: rgba(244,114,182,0.15); color: #f9a8d4; }}
.badge-tipo.tipo-pp {{ background: rgba(16,185,129,0.1); color: #6ee7b7; }}
.badge-tipo.tipo-lc {{ background: rgba(245,158,11,0.1); color: #fcd34d; }}
.badge-tipo.tipo-bol {{ background: rgba(168,85,247,0.1); color: #d8b4fe; }}

.card-costs {{
  margin-left: auto;
  display: flex; gap: 6px; align-items: center;
}}
.cost-pill {{
  display: flex; flex-direction: column; align-items: center;
  background: rgba(0,0,0,0.3); padding: 4px 10px; border-radius: 8px;
  border: 1px solid var(--border);
  min-width: 60px;
}}
.cost-pill .cp-label {{ font-size: 9px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.8px; line-height: 1; font-weight: 600; }}
.cost-pill .cp-val {{ font-size: 14px; font-weight: 800; font-family: 'Fira Code', monospace; line-height: 1.2; }}
.cost-pill.pill-excellent .cp-val {{ color: var(--green); }}
.cost-pill.pill-excellent .cp-label {{ color: var(--green); }}
.cost-pill.pill-good .cp-val {{ color: #fcd34d; }}
.cost-pill.pill-mid .cp-val {{ color: var(--yellow); }}
.cost-pill.pill-bad .cp-val {{ color: var(--red); }}
.cost-pill.pill-na .cp-val {{ color: var(--text-dim); }}

.card-content {{ padding: 14px; flex: 1; display: flex; flex-direction: column; }}
.card-name {{ font-size: 14px; font-weight: 700; line-height: 1.3; margin-bottom: 4px; }}
.card-title {{ font-size: 12px; color: var(--text-muted); font-style: italic; margin-bottom: 10px; }}

.card-metrics {{
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px;
  margin: 10px 0; padding: 10px;
  background: rgba(255,255,255,0.03); border-radius: 8px;
}}
.metric {{ display: flex; flex-direction: column; align-items: center; text-align: center; }}
.m-label {{ font-size: 9px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.6px; line-height: 1.2; }}
.m-val {{ font-size: 13px; font-weight: 700; font-family: 'Fira Code', monospace; margin-top: 1px; }}

.card-funnel {{
  display: flex; align-items: center; gap: 4px;
  font-size: 10px; padding: 10px 6px;
  background: rgba(0,0,0,0.2); border-radius: 8px;
  margin: 6px 0;
  overflow-x: auto;
}}
.funnel-step {{ display: flex; flex-direction: column; align-items: center; flex: 1; }}
.funnel-step.buy {{ color: var(--green); font-weight: 700; }}
.fs-num {{ font-size: 11px; font-weight: 700; font-family: 'Fira Code', monospace; }}
.fs-lbl {{ font-size: 9px; color: var(--text-dim); text-transform: uppercase; }}
.fs-arrow {{ color: var(--text-dim); }}

.card-body {{
  margin: 10px 0; padding: 10px 12px;
  background: rgba(255,255,255,0.02);
  border-left: 2px solid var(--border);
  font-size: 11px; color: var(--text-muted); line-height: 1.55;
  border-radius: 0 6px 6px 0;
  max-height: 80px; overflow: hidden;
  position: relative;
  white-space: pre-wrap;
}}
.card-body::after {{
  content: ''; position: absolute; bottom: 0; left: 0; right: 0;
  height: 30px; background: linear-gradient(180deg, transparent, rgba(7,7,13,0.95));
}}

.card-meta-info {{
  font-size: 10px; color: var(--text-muted); line-height: 1.5;
  border-top: 1px solid var(--border); padding-top: 8px; margin-top: 8px;
}}
.meta-row {{ margin-bottom: 2px; }}
.meta-key {{ color: var(--text-dim); font-weight: 600; }}

.card-actions {{
  display: flex; gap: 6px; margin-top: 10px;
  padding-top: 10px; border-top: 1px solid var(--border);
}}
.btn-preview {{
  text-decoration: none;
  background: var(--bg-card); border: 1px solid var(--border);
  color: var(--text-muted); padding: 5px 10px; border-radius: 6px;
  font-size: 11px; transition: all 0.2s;
  flex: 1; text-align: center;
}}
.btn-preview:hover {{ background: var(--bg-card-hover); color: var(--text); border-color: var(--border-hover); }}
.btn-link {{ background: var(--blue-bg); color: #93c5fd; border-color: rgba(59,130,246,0.3); }}

.pill-excellent {{ color: var(--green); }}
.pill-good {{ color: #fcd34d; }}
.pill-mid {{ color: var(--yellow); }}
.pill-bad {{ color: var(--red); }}
.pill-na {{ color: var(--text-dim); }}

footer {{
  padding: 32px 0; text-align: center;
  border-top: 1px solid var(--border); margin-top: 40px;
  font-size: 11px; color: var(--text-dim);
}}

@media (max-width: 1024px) {{
  .creatives-grid {{ grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); }}
}}
@media (max-width: 768px) {{
  .profile-header {{ flex-direction: column; text-align: center; }}
  .profile-stats {{ width: 100%; }}
  .creatives-grid {{ grid-template-columns: 1fr; }}
}}

@media print {{ body {{ background: white; color: black; }} header {{ position: static; }} }}
</style>
</head>
<body>

<header>
  <div class="container">
    <div class="header-inner">
      <div class="header-brand">
        {logo_html}
        <div class="header-title">
          <h1>{html.escape(cli_nome)} · Criativos Top Performers</h1>
          <p>{len(profile_datas)} perfil(is) · {total_ads} criativos analisados</p>
        </div>
      </div>
      <div>
        <span class="period-badge">{period}</span>
      </div>
    </div>
    <div class="profile-nav">
      {profile_nav}
    </div>
  </div>
</header>

<div class="container">

  <div class="global-stats">
    <div class="gstat"><div class="gstat-label">Total Investido</div><div class="gstat-value">R${total_spend:,.0f}</div></div>
    <div class="gstat"><div class="gstat-label">Criativos Top</div><div class="gstat-value">{total_ads}</div></div>
    <div class="gstat"><div class="gstat-label">Compras Totais</div><div class="gstat-value" style="color:var(--green)">{total_buy:,}</div></div>
    <div class="gstat"><div class="gstat-label">Leads Totais</div><div class="gstat-value" style="color:var(--blue)">{total_lead:,}</div></div>
    <div class="gstat"><div class="gstat-label">CPP Médio</div><div class="gstat-value" style="color:var(--green)">R${(total_spend/total_buy if total_buy else 0):.2f}</div></div>
  </div>

  <div class="legend-bar">
    <span class="legend-item"><strong>CPP</strong> = Custo por Compra (spend / purchases)</span>
    <span class="legend-item"><strong>CPL</strong> = Custo por Lead (spend / leads)</span>
    <span class="legend-item"><strong>CPC</strong> = Custo por Clique</span>
    <span class="legend-item"><strong>CTR</strong> = Click-Through Rate (cliques / impressões)</span>
    <span class="legend-item legend-info">Para campanhas de LEADS, mostramos CPL + CPP juntos quando há compras diretas.</span>
  </div>

  <div class="filters-bar">
    <div class="filter-group">
      <span class="filter-label">Objetivo:</span>
      <button class="filter-btn active" data-filter="objetivo" data-value="all" onclick="toggleFilter(this)">Todos</button>
      {obj_filter_btns}
    </div>
    <div class="filter-group">
      <span class="filter-label">Conta:</span>
      <button class="filter-btn active" data-filter="tipo" data-value="all" onclick="toggleFilter(this)">Todas</button>
      {tipo_filter_btns}
    </div>
    <div class="filter-group" style="margin-left:auto">
      <span class="filter-label">Ordenar:</span>
      <select class="sort-select" onchange="sortCards(this.value)">
        <option value="buy-desc">Compras ↓</option>
        <option value="cpp-asc">CPP ↑ (menor)</option>
        <option value="cpp-desc">CPP ↓ (maior)</option>
        <option value="spend-desc">Spend ↓</option>
      </select>
    </div>
  </div>

  {sections_html}

</div>

<footer>
  <div class="container">
    Relatório gerado por <strong>ads-creatives-pro</strong> · Dados via Meta Ads API · {datetime.now().strftime('%d/%m/%Y %H:%M')}<br>
    URLs do CDN do Meta podem expirar após algumas horas. Re-execute a skill se necessário.
  </div>
</footer>

<script>
// Estado dos filtros
const filterState = {{
  objetivo: 'all',
  tipo: 'all'
}};

function toggleFilter(btn) {{
  const dim = btn.dataset.filter;
  const val = btn.dataset.value;
  document.querySelectorAll(`.filter-btn[data-filter="${{dim}}"]`).forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  filterState[dim] = val;
  applyFilters();
}}

function applyFilters() {{
  document.querySelectorAll('.creative-card').forEach(card => {{
    const objMatch = filterState.objetivo === 'all' || card.dataset.objetivo === filterState.objetivo;
    const tipoMatch = filterState.tipo === 'all' || card.dataset.tipo === filterState.tipo;
    card.classList.toggle('hidden', !(objMatch && tipoMatch));
  }});
}}

function sortCards(mode) {{
  document.querySelectorAll('.creatives-grid').forEach(grid => {{
    const cards = Array.from(grid.querySelectorAll('.creative-card'));
    cards.sort((a, b) => {{
      const av = parseFloat(a.dataset[mode.split('-')[0] === 'buy' ? 'buy' : 'cpp'] || a.dataset.spend || 0);
      const bv = parseFloat(b.dataset[mode.split('-')[0] === 'buy' ? 'buy' : 'cpp'] || b.dataset.spend || 0);
      return mode.endsWith('-asc') ? av - bv : bv - av;
    }});
    cards.forEach(c => grid.appendChild(c));
  }});
}}
</script>

</body>
</html>'''

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_out)
    return output_path


def cmd_generate(args):
    """Comando principal."""
    data = load_clientes_yaml()
    client = data.get('clientes', {}).get(args.client)
    if not client:
        print(f"ERRO: cliente '{args.client}' não encontrado")
        sys.exit(1)

    profile_slugs = [s.strip() for s in args.profiles.split(',') if s.strip()]
    if not profile_slugs:
        # use todos
        profile_slugs = [p['slug'] for p in client.get('perfis', [])]

    profile_datas = []
    for slug in profile_slugs:
        pd = load_profile_data(args.client, slug, args.since, args.until)
        if pd:
            profile_datas.append(pd)

    if not profile_datas:
        print(f"ERRO: nenhum dado encontrado. Rode fetch_creatives.py antes.")
        sys.exit(1)

    period = f"{args.since} → {args.until}"
    output_path = args.output or f"d:/tmp/criativos-{args.client}-{args.since.replace('-','')}_{args.until.replace('-','')}.html"
    render_html(client, profile_datas, period, output_path)
    print(f"\nOK Relatório gerado: {output_path}")
    print(f"  {len(profile_datas)} perfil(is) · {sum(len(pd.get('ads',[])) for pd in profile_datas)} criativos")


def main():
    parser = argparse.ArgumentParser(prog='generate_report')
    parser.add_argument('--client', required=True)
    parser.add_argument('--profiles', default='', help='CSV de slugs. Vazio = todos do cliente')
    parser.add_argument('--since', required=True)
    parser.add_argument('--until', required=True)
    parser.add_argument('--output', help='Caminho do HTML de saída')
    args = parser.parse_args()
    cmd_generate(args)


if __name__ == '__main__':
    main()
