"""Exceções customizadas da camada de aplicação."""


class AppError(Exception):
    """Erro de negócio com status HTTP associado."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
