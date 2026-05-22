#!/usr/bin/env python3
"""
Ads Creatives Pro - Fetch Top Criativos com mídia HD.

Comandos:
  list-clients                    Lista clientes/perfis cadastrados
  fetch --client X --profile Y    Busca top criativos com imagens HD + vídeos
"""
import argparse
import json
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.api import init_api, load_clientes_yaml, get_profile, data_dir
from lib.creatives import parse_insights, enrich_creative


def cmd_list_clients(args):
    """Lista clientes/perfis cadastrados."""
    data = load_clientes_yaml()
    clientes = data.get('clientes', {})
    print(f"\n{'='*80}")
    print(f"{len(clientes)} cliente(s) cadastrado(s)")
    print(f"{'='*80}\n")
    for slug, c in clientes.items():
        print(f"[CLIENTE] {slug} — {c.get('nome', '?')}")
        for p in c.get('perfis', []):
            num_contas = len(p.get('contas', []))
            print(f"     +- {p['slug']:<20} {p.get('nome', '?'):<25} ({num_contas} conta(s))")
        print()


def fetch_account_creatives(account_id, since, until, min_spend=200, min_purchases=3):
    """Busca top ads de uma conta no período, com métricas básicas."""
    from facebook_business.adobjects.adaccount import AdAccount

    account = AdAccount(account_id)
    params = {
        'time_range': {'since': since, 'until': until},
        'level': 'ad',
        'fields': [
            'ad_name', 'ad_id', 'campaign_name', 'campaign_id',
            'adset_name', 'adset_id', 'objective',
            'spend', 'impressions', 'clicks', 'ctr', 'cpc', 'cpm',
            'actions', 'cost_per_action_type', 'reach', 'frequency',
            'video_p25_watched_actions', 'video_p50_watched_actions',
            'video_p75_watched_actions', 'video_p100_watched_actions',
        ],
        'time_increment': 'all_days',
        'limit': 500,
        'filtering': [{'field': 'spend', 'operator': 'GREATER_THAN', 'value': min_spend}],
    }

    insights = account.get_insights(params=params)
    ads = []
    for ins in insights:
        d = dict(ins)
        metrics = parse_insights(d)
        # filtrar por mínimo de conversões
        if metrics['purchases'] < min_purchases and metrics['leads'] < min_purchases * 3:
            continue
        ad_data = {
            'ad_id': d.get('ad_id'),
            'ad_name': d.get('ad_name', '?'),
            'campaign_id': d.get('campaign_id'),
            'campaign_name': d.get('campaign_name', ''),
            'adset_id': d.get('adset_id'),
            'adset_name': d.get('adset_name', ''),
            'objective': d.get('objective', ''),
            'account_id': account_id,
            **metrics,
        }
        ads.append(ad_data)
    return ads


def cmd_fetch(args):
    """Busca top criativos do perfil informado."""
    init_api()
    client, profile = get_profile(args.client, args.profile)

    print(f"\n>>> Cliente: {client.get('nome')}")
    print(f"   Perfil:  {profile.get('nome')} ({profile.get('show', '')})")
    print(f"   Período: {args.since} → {args.until}")
    print(f"   Contas:  {len(profile.get('contas', []))}\n")

    all_ads = []
    for conta in profile.get('contas', []):
        acct_id = conta['id']
        tipo = conta.get('tipo', '')
        print(f"   - Buscando {acct_id} ({tipo})...", flush=True)
        try:
            ads = fetch_account_creatives(
                acct_id, args.since, args.until,
                min_spend=args.min_spend, min_purchases=args.min_purchases,
            )
            for a in ads:
                a['conta_tipo'] = tipo
                a['conta_nome'] = conta.get('nome', '')
            print(f"      {len(ads)} ads candidatos com >R${args.min_spend} gastos", flush=True)
            all_ads.extend(ads)
        except Exception as e:
            print(f"      [!] erro: {e}", flush=True)

    # ordenar por compras desc, depois leads desc
    all_ads.sort(key=lambda x: (x.get('purchases', 0), x.get('leads', 0)), reverse=True)

    # pegar top N
    top = all_ads[:args.top]
    print(f"\n   OK {len(all_ads)} ads totais · top {len(top)} selecionados")
    print(f"   [IMG]  Buscando criativos HD + previews...\n")

    # enriquecer com mídia HD
    for i, ad in enumerate(top, 1):
        print(f"      [{i}/{len(top)}] {ad.get('ad_name', '?')[:50]}", flush=True)
        try:
            enrich_creative(ad['account_id'], ad)
        except Exception as e:
            ad['enrich_error'] = str(e)
            print(f"         [!] {e}", flush=True)

    # adicionar metadata
    output = {
        'client': args.client,
        'profile': args.profile,
        'profile_data': profile,
        'period': {'since': args.since, 'until': args.until},
        'config': {'min_spend': args.min_spend, 'min_purchases': args.min_purchases, 'top': args.top},
        'total_ads_found': len(all_ads),
        'top_ads_selected': len(top),
        'ads': top,
    }

    # salvar
    out_dir = data_dir(args.client)
    period_str = f"{args.since.replace('-','')}_{args.until.replace('-','')}"
    out_path = out_dir / f"{args.profile}_{period_str}.json"
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False, default=str)

    print(f"\n   [OK] Salvo em: {out_path}")
    print(f"\n   [STATS] Resumo top {len(top)}:")
    total_spend = sum(a['spend'] for a in top)
    total_buy = sum(a['purchases'] for a in top)
    total_lead = sum(a['leads'] for a in top)
    print(f"      Spend: R${total_spend:,.2f}")
    print(f"      Compras: {total_buy}")
    print(f"      Leads: {total_lead}")
    if total_buy:
        print(f"      CPP médio: R${total_spend/total_buy:.2f}")

    return out_path


def main():
    parser = argparse.ArgumentParser(prog='fetch_creatives')
    sub = parser.add_subparsers(dest='cmd', required=True)

    p_list = sub.add_parser('list-clients', help='Lista clientes cadastrados')
    p_list.set_defaults(func=cmd_list_clients)

    p_fetch = sub.add_parser('fetch', help='Busca top criativos com mídia HD')
    p_fetch.add_argument('--client', required=True, help='Slug do cliente')
    p_fetch.add_argument('--profile', required=True, help='Slug do perfil/artista')
    p_fetch.add_argument('--since', required=True, help='YYYY-MM-DD')
    p_fetch.add_argument('--until', required=True, help='YYYY-MM-DD')
    p_fetch.add_argument('--top', type=int, default=20, help='Top N criativos')
    p_fetch.add_argument('--min-spend', type=float, default=200, help='Gasto mínimo')
    p_fetch.add_argument('--min-purchases', type=int, default=3, help='Compras mínimas')
    p_fetch.set_defaults(func=cmd_fetch)

    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
