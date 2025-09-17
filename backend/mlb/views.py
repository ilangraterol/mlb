import json
import urllib.request
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

API_BASE_URL = 'https://statsapi.mlb.com/api/v1'

def proxy_mlb_request(endpoint, params=None):
    """Función auxiliar para realizar peticiones a la API de MLB"""
    url = f"{API_BASE_URL}/{endpoint}"
    if params:
        url += '?' + '&'.join(f"{k}={v}" for k, v in params.items())
    
    try:
        request = urllib.request.Request(url)
        with urllib.request.urlopen(request) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        return {'error': str(e)}

@require_http_methods(['GET'])
def standings(request):
    """Vista para obtener las posiciones"""
    params = {
        'leagueId': request.GET.get('leagueId'),
        'season': request.GET.get('season')
    }
    data = proxy_mlb_request('standings', params)
    return JsonResponse(data)

@require_http_methods(['GET'])
def stats(request):
    """Vista para obtener estadísticas"""
    params = {
        'stats': request.GET.get('stats'),
        'group': request.GET.get('group'),
        'season': request.GET.get('season'),
        'sortStat': request.GET.get('sortStat'),
        'limit': request.GET.get('limit')
    }
    # Eliminar parámetros None
    params = {k: v for k, v in params.items() if v is not None}
    
    data = proxy_mlb_request('stats', params)
    return JsonResponse(data)
