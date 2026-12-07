import json
import urllib.request

from django.core.cache import cache

URL = 'https://dog.ceo/api/breeds/list/all'


def listar_racas():
    """Busca as raças na Dog CEO API. Retorna (lista, erro).
    Se a API falhar, retorna ([], True) e o usuário digita a raça manualmente."""
    racas = cache.get('racas_caes')  # evita consultar a API toda vez
    if racas:
        return racas, False
    try:
        with urllib.request.urlopen(URL, timeout=4) as resp:
            dados = json.load(resp)['message']
        racas = []
        for raca, subracas in dados.items():
            if subracas:
                racas += [f'{s.title()} {raca.title()}' for s in subracas]
            else:
                racas.append(raca.title())
        racas.sort()
        cache.set('racas_caes', racas, 60 * 60)
        return racas, False
    except Exception:  # timeout, sem internet, JSON inválido...
        return [], True
