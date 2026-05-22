#!/usr/bin/env python3
"""
Ads Creatives Pro - Auto-extrai identidade visual do Instagram do artista.

Estratégia:
1. Lê instagram_id do contas.yaml (meta-ads-ratos) ou perfil
2. Se não tiver, busca instagram_actor_id do AdAccount
3. Pega profile_picture_url via Instagram Graph API
4. Extrai cores dominantes da imagem (colorthief)
5. Atualiza clientes.yaml com brand.color_primary, color_secondary, avatar_url
"""
import argparse
import json
import sys
import os
import urllib.request
import io
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.api import init_api, load_clientes_yaml, save_clientes_yaml, get_profile, data_dir


def get_instagram_id_from_account(account_id):
    """Tenta extrair instagram_actor_id via promoted_object dos ads recentes."""
    from facebook_business.adobjects.adaccount import AdAccount
    try:
        account = AdAccount(account_id)
        # Tenta via campanhas: promoted_object às vezes tem instagram_actor_id
        # ou usuários do account
        cursor = account.get_ads(fields=['creative'], params={'limit': 1})
        for ad in cursor:
            d = dict(ad)
            cid = d.get('creative', {}).get('id')
            if cid:
                from facebook_business.adobjects.adcreative import AdCreative
                creative = AdCreative(cid)
                cdata = creative.api_get(fields=['instagram_actor_id', 'object_story_spec'])
                cd = dict(cdata)
                ig_id = cd.get('instagram_actor_id')
                if not ig_id:
                    oss = cd.get('object_story_spec', {}) or {}
                    ig_id = oss.get('instagram_actor_id')
                if ig_id:
                    return ig_id
        return None
    except Exception:
        return None


def get_ig_profile(ig_user_id):
    """Busca dados do perfil Instagram via Graph API."""
    from facebook_business.api import FacebookAdsApi
    api = FacebookAdsApi.get_default_api()
    try:
        result = api.call(
            'GET',
            (f'/{ig_user_id}',),
            params={'fields': 'name,username,profile_picture_url,biography,followers_count,media_count'},
        )
        return result.json()
    except Exception as e:
        # Fallback: tentar como página
        try:
            result = api.call(
                'GET',
                (f'/{ig_user_id}',),
                params={'fields': 'name,username,profile_picture_url'},
            )
            return result.json()
        except Exception as e2:
            return {'error': str(e2)}


def get_ig_business_profile(page_id):
    """Para Page IDs, pega o instagram_business_account vinculado e seus dados."""
    from facebook_business.api import FacebookAdsApi
    api = FacebookAdsApi.get_default_api()
    try:
        # Primeiro pega o IG business account vinculado à página
        result = api.call('GET', (f'/{page_id}',), params={'fields': 'instagram_business_account,name'})
        data = result.json()
        ig_account = data.get('instagram_business_account', {}).get('id')
        if not ig_account:
            return {'error': 'no_instagram_business_account'}
        # Agora pega dados do IG
        return get_ig_profile(ig_account)
    except Exception as e:
        return {'error': str(e)}


def download_image(url):
    """Baixa uma imagem em memória."""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read()
    except Exception as e:
        print(f"   [!] erro download imagem: {e}", file=sys.stderr)
        return None


def extract_colors_from_image(image_bytes, num_colors=5):
    """Extrai N cores dominantes de uma imagem."""
    try:
        from colorthief import ColorThief
    except ImportError:
        print("   [!] colorthief não instalado. rode: pip install colorthief", file=sys.stderr)
        return None

    try:
        ct = ColorThief(io.BytesIO(image_bytes))
        dominant = ct.get_color(quality=1)
        palette = ct.get_palette(color_count=num_colors, quality=1)
        return {
            'dominant': '#{:02x}{:02x}{:02x}'.format(*dominant),
            'palette': ['#{:02x}{:02x}{:02x}'.format(*c) for c in palette],
        }
    except Exception as e:
        print(f"   [!] erro colorthief: {e}", file=sys.stderr)
        return None


def cmd_extract(args):
    """Extrai brand do Instagram para um perfil."""
    init_api()
    data = load_clientes_yaml()
    if not data:
        print(f"ERRO: clientes.yaml vazio ou inválido", file=sys.stderr)
        sys.exit(1)
    # Encontrar o perfil dentro da `data` para modificar in-place
    client = data.get('clientes', {}).get(args.client)
    if not client:
        print(f"ERRO: cliente '{args.client}' não encontrado", file=sys.stderr)
        sys.exit(1)
    profile = None
    for p in client.get('perfis', []):
        if p.get('slug') == args.profile:
            profile = p
            break
    if not profile:
        print(f"ERRO: perfil '{args.profile}' não encontrado", file=sys.stderr)
        sys.exit(1)

    print(f"\n[BRAND] Extraindo brand de {profile.get('nome')}")

    ig_id = profile.get('instagram_id')
    ig_handle = profile.get('instagram', '').lstrip('@')

    # Estratégia 1: instagram_id direto se cadastrado
    ig_data = None
    if ig_id:
        print(f"   - Usando instagram_id cadastrado: {ig_id}")
        ig_data = get_ig_profile(ig_id)

    # Estratégia 2: pegar do AdAccount
    if not ig_data or 'error' in ig_data:
        print(f"   - Buscando instagram_actor_id das contas vinculadas...")
        for conta in profile.get('contas', []):
            ig_actor_id = get_instagram_id_from_account(conta['id'])
            if ig_actor_id:
                print(f"      encontrado em {conta['id']}: {ig_actor_id}")
                ig_id = ig_actor_id
                profile['instagram_id'] = ig_actor_id
                ig_data = get_ig_profile(ig_actor_id)
                if ig_data and 'error' not in ig_data:
                    break

    if not ig_data or 'error' in ig_data:
        print(f"   [X] Não foi possível obter dados do Instagram.")
        print(f"     Resposta: {ig_data}")
        # Aplicar defaults baseados no gênero
        defaults = default_brand_for_genre(profile.get('genero', ''))
        profile.setdefault('brand', {}).update(defaults)
        print(f"   - Aplicando paleta padrão para gênero '{profile.get('genero', '')}': {defaults}")
        save_clientes_yaml(data)
        return

    print(f"   OK Instagram: @{ig_data.get('username', '?')} ({ig_data.get('name', '?')})")
    avatar_url = ig_data.get('profile_picture_url', '')
    bio = ig_data.get('biography', '') or ig_data.get('description', '')

    # Baixar avatar e extrair cores
    colors = None
    if avatar_url:
        print(f"   - Baixando avatar...")
        img_bytes = download_image(avatar_url)
        if img_bytes:
            colors = extract_colors_from_image(img_bytes, num_colors=5)
            if colors:
                print(f"   [BRAND] Cor dominante: {colors['dominant']}")
                print(f"      Paleta: {', '.join(colors['palette'])}")

                # Salvar avatar local
                out_dir = data_dir(args.client, 'avatars')
                avatar_path = out_dir / f"{args.profile}.jpg"
                avatar_path.write_bytes(img_bytes)
                print(f"      Avatar salvo em: {avatar_path}")

    # Atualizar perfil
    brand = profile.setdefault('brand', {})
    brand['avatar_url'] = avatar_url
    brand['bio'] = bio[:300] if bio else ''
    if colors:
        brand['color_primary'] = colors['palette'][0]
        brand['color_secondary'] = colors['palette'][1] if len(colors['palette']) > 1 else colors['dominant']
        brand['color_accent'] = colors['palette'][2] if len(colors['palette']) > 2 else colors['dominant']
        brand['palette'] = colors['palette']
        brand['dominant'] = colors['dominant']

    save_clientes_yaml(data)
    print(f"\n   OK Brand atualizada em clientes.yaml\n")


def default_brand_for_genre(genero):
    """Paleta default por gênero/tipo de show, quando IG não está acessível."""
    genero = (genero or '').lower()
    if 'cristão' in genero or 'gospel' in genero or 'pregador' in genero or 'evangélico' in genero:
        return {
            'color_primary': '#3B82F6',  # azul
            'color_secondary': '#FBBF24',  # dourado
            'color_accent': '#F59E0B',
            'palette': ['#3B82F6', '#FBBF24', '#F59E0B', '#10B981', '#0F172A'],
        }
    if 'infantil' in genero or 'crianças' in genero:
        return {
            'color_primary': '#F472B6',
            'color_secondary': '#FACC15',
            'color_accent': '#22D3EE',
            'palette': ['#F472B6', '#FACC15', '#22D3EE', '#10B981', '#A78BFA'],
        }
    # comédia / stand-up
    return {
        'color_primary': '#8B5CF6',
        'color_secondary': '#EC4899',
        'color_accent': '#F59E0B',
        'palette': ['#8B5CF6', '#EC4899', '#F59E0B', '#3B82F6', '#06B6D4'],
    }


def cmd_extract_all(args):
    """Extrai brand de todos os perfis de um cliente."""
    data = load_clientes_yaml()
    client = data.get('clientes', {}).get(args.client)
    if not client:
        print(f"ERRO: cliente '{args.client}' não encontrado", file=sys.stderr)
        sys.exit(1)
    for p in client.get('perfis', []):
        args2 = argparse.Namespace(client=args.client, profile=p['slug'])
        try:
            cmd_extract(args2)
        except SystemExit:
            continue
        except Exception as e:
            print(f"   [!] erro com {p['slug']}: {e}")


def main():
    parser = argparse.ArgumentParser(prog='fetch_brand_identity')
    sub = parser.add_subparsers(dest='cmd', required=True)

    p_ex = sub.add_parser('extract', help='Extrai brand de um perfil')
    p_ex.add_argument('--client', required=True)
    p_ex.add_argument('--profile', required=True)
    p_ex.set_defaults(func=cmd_extract)

    p_all = sub.add_parser('extract-all', help='Extrai brand de todos perfis de um cliente')
    p_all.add_argument('--client', required=True)
    p_all.set_defaults(func=cmd_extract_all)

    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
