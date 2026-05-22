#!/usr/bin/env python3
"""Aplica brand defaults aos perfis sem brand definida."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.api import load_clientes_yaml, save_clientes_yaml

# Paletas custom por artista (manualmente curadas)
ARTIST_BRANDS = {
    'bruna-louise': {
        'color_primary': '#8B5CF6',
        'color_secondary': '#EC4899',
        'color_accent': '#F472B6',
    },
    'renato-albani': {
        'color_primary': '#3B82F6',
        'color_secondary': '#06B6D4',
        'color_accent': '#0EA5E9',
    },
    'whindersson-nunes': {
        'color_primary': '#F59E0B',
        'color_secondary': '#EF4444',
        'color_accent': '#FB923C',
    },
    'deive-leonardo': {
        'color_primary': '#1E40AF',
        'color_secondary': '#FBBF24',
        'color_accent': '#3B82F6',
    },
    '3-porquinhos': {
        'color_primary': '#F472B6',
        'color_secondary': '#FACC15',
        'color_accent': '#22D3EE',
    },
    'arianna-nutt': {
        'color_primary': '#A78BFA',
        'color_secondary': '#FB923C',
        'color_accent': '#F472B6',
    },
}

data = load_clientes_yaml()
if not data:
    print("ERRO: yaml vazio")
    sys.exit(1)

for client_slug, client in data.get('clientes', {}).items():
    for profile in client.get('perfis', []):
        slug = profile.get('slug')
        brand = profile.setdefault('brand', {})
        # se já tem color_primary, manter
        if brand.get('color_primary'):
            continue
        if slug in ARTIST_BRANDS:
            brand.update(ARTIST_BRANDS[slug])
            print(f"  - {slug}: aplicado {ARTIST_BRANDS[slug]['color_primary']}")
        else:
            print(f"  - {slug}: sem default, mantendo vazio")

if save_clientes_yaml(data):
    print("\nOK clientes.yaml atualizado")
