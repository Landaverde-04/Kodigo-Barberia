from django.conf import settings
from django.core.exceptions import PermissionDenied

from seguridad.roles import ADMINISTRADOR, BARBERO, CLIENTE, obtener_rol


def identidad_barberia(request):
    try:
        rol = obtener_rol(request.user)
    except PermissionDenied:
        rol = None
    return {
        "nombre_barberia": settings.NOMBRE_BARBERIA,
        "nav_administrador": rol == ADMINISTRADOR,
        "nav_barbero": rol == BARBERO,
        "nav_cliente": rol == CLIENTE,
    }
