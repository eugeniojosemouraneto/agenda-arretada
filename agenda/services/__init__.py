"""Camada de serviços (casos de uso) do domínio agenda."""

from .area import PALETA_CORES_AREA, sugerir_cor_area, criar_area, listar_areas

__all__ = [
    'PALETA_CORES_AREA', 'sugerir_cor_area', 'criar_area', 'listar_areas',
]