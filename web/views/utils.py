from django.http import HttpRequest
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme


def obter_url_retorno_segura(
    request: HttpRequest, 
    fallback: str
) -> str:
    
    destino: str = (
        request.POST.get('next') or 
        request.GET.get('next') or 
        ''
    ).strip()
    
    if destino and url_has_allowed_host_and_scheme(
        url=destino,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return destino
    
    return reverse(fallback)