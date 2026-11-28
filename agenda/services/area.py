"""Casos de uso e funções auxiliares do domínio Área."""

from agenda.models import Area


PALETA_CORES_AREA = (
    '#3B82F6',  # Azul
    '#10B981',  # Verde Esmeralda
    '#F59E0B',  # Ambar
    '#EF4444',  # Vermelho
    '#8B5CF6',  # Roxo
    '#EC4899',  # Rosa
    '#14B8A6',  # Turquesa
    '#F97316',  # Laranja
    '#6366F1',  # Indigo
    '#84CC16',  # Lima
    '#06B6D4',  # Ciano
    '#A855F7',  # Violeta
    '#2563EB',  # Azul Royal
    '#059669',  # Verde Floresta
    '#D97706',  # Ocre
    '#DC2626',  # Carmesim
    '#7C3AED',  # Ametista
    '#DB2777',  # Magenta
    '#0D9488',  # Verde Petroleo
    '#EA580C',  # Terracota
    '#4F46E5',  # Azul Cobalto
    '#65A30D',  # Verde Oliva
    '#0284C7',  # Azul Ceruleo
    '#9333EA',  # Orquidea
)

def sugerir_cor_area(usuario):
    cores_em_uso = {
        cor.upper()
        for cor in Area.objects.filter(
            usuario=usuario,
            foi_arquivado=False,
        ).values_list('cor', flat=True)
        if cor
    }

    for cor in PALETA_CORES_AREA:
        if cor.upper() not in cores_em_uso:
            return cor

    indice_ciclico = len(cores_em_uso) % len(PALETA_CORES_AREA)
    return PALETA_CORES_AREA[indice_ciclico]