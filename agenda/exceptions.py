class RegraNegocioError(Exception):
    """Exceção base para violações de regras de negócio do domínio agenda."""


class AreaDuplicadaError(RegraNegocioError):
    """Lançada quando o usuário tenta cadastrar ou renomear uma Área com nome já existente na sua conta."""


class PermissaoNegadaError(RegraNegocioError):
    """Lançada quando um usuário tenta acessar ou manipular um recurso pertencente a outro usuário."""


class DataInvalidaError(RegraNegocioError):
    """Lançada quando há inconsistência cronológica em datas/horários (ex.: fim anterior ao início)."""


class RecursoNaoEncontradoError(RegraNegocioError):
    """Lançada quando uma Área, Evento ou Tarefa solicitado não existe."""