"""Wrapper de inicialização da Meta Ads API. Reaproveita o token da meta-ads-ratos."""
import os
import sys
from pathlib import Path


def _load_dotenv(path):
    if not path.exists():
        return
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' in line:
            k, _, v = line.partition('=')
            v = v.strip().strip('"').strip("'")
            if v and not os.environ.get(k.strip()):
                os.environ[k.strip()] = v


def init_api():
    """Inicializa Facebook Business SDK lendo .env da meta-ads-ratos."""
    # Procura .env em múltiplos locais possíveis
    candidates = [
        Path.home() / ".claude" / "skills" / "meta-ads-ratos" / ".env",
        Path(__file__).resolve().parents[3] / "meta-ads-ratos" / ".env",
    ]
    for c in candidates:
        _load_dotenv(c)

    token = os.environ.get('META_ADS_TOKEN')
    app_id = os.environ.get('META_APP_ID')
    if not token:
        print("ERRO: META_ADS_TOKEN não encontrado. Configure ~/.claude/skills/meta-ads-ratos/.env", file=sys.stderr)
        sys.exit(1)

    print(f"Token carregado ({token[:6]}...{token[-4:]})", file=sys.stderr)

    from facebook_business.api import FacebookAdsApi
    FacebookAdsApi.init(access_token=token, app_id=app_id or None)


def load_clientes_yaml():
    """Carrega clientes.yaml da skill."""
    import yaml
    path = Path(__file__).resolve().parents[2] / "clientes.yaml"
    with open(path, encoding='utf-8') as f:
        return yaml.safe_load(f)


def save_clientes_yaml(data):
    """Salva clientes.yaml com backup automático e gravação atômica."""
    import yaml
    import shutil
    if not data or not isinstance(data, dict):
        print(f"ABORT: não vou salvar dados vazios/inválidos em clientes.yaml", file=sys.stderr)
        return False
    path = Path(__file__).resolve().parents[2] / "clientes.yaml"
    # backup
    if path.exists():
        bkp = path.with_suffix('.yaml.bak')
        shutil.copy2(path, bkp)
    # atomic write via tmp file
    tmp = path.with_suffix('.yaml.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False, default_flow_style=False)
    tmp.replace(path)
    return True


def get_profile(client_slug, profile_slug):
    """Retorna o dicionário do perfil. Erra se não existir."""
    data = load_clientes_yaml()
    client = data.get('clientes', {}).get(client_slug)
    if not client:
        print(f"ERRO: cliente '{client_slug}' não encontrado em clientes.yaml", file=sys.stderr)
        sys.exit(1)
    for p in client.get('perfis', []):
        if p.get('slug') == profile_slug:
            return client, p
    print(f"ERRO: perfil '{profile_slug}' não encontrado para cliente '{client_slug}'", file=sys.stderr)
    sys.exit(1)


def data_dir(client_slug, sub=''):
    """Retorna o caminho do diretório de dados de um cliente."""
    base = Path(__file__).resolve().parents[2] / "data" / client_slug
    if sub:
        base = base / sub
    base.mkdir(parents=True, exist_ok=True)
    return base
