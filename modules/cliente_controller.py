from typing import Iterable, Optional

from database.db import Cliente
from modules.cliente_service import ClienteService


class ClienteController:
    def __init__(self, service: ClienteService) -> None:
        self._service = service

    def validar_cliente(
        self,
        nome: str,
        telefone: str = "",
        email: str = "",
        instagram: str = "",
        empresa: str = "",
        cidade: str = "",
        whatsapp: str = "",
        cliente_id: Optional[int] = None,
    ) -> Optional[str]:
        return self._service.validar_cliente(
            nome=nome,
            telefone=telefone,
            email=email,
            instagram=instagram,
            empresa=empresa,
            cidade=cidade,
            whatsapp=whatsapp,
            cliente_id=cliente_id,
        )

    def salvar_cliente(
        self,
        nome: str,
        telefone: str = "",
        observacao: str = "",
        cliente_id: Optional[int] = None,
        email: Optional[str] = None,
        instagram: Optional[str] = None,
        empresa: Optional[str] = None,
        cidade: Optional[str] = None,
        whatsapp: Optional[str] = None,
    ) -> None:
        self._service.salvar_cliente(
            nome=nome,
            telefone=telefone,
            observacao=observacao,
            cliente_id=cliente_id,
            email=email,
            instagram=instagram,
            empresa=empresa,
            cidade=cidade,
            whatsapp=whatsapp,
        )

    def buscar_clientes(
        self,
        termo: Optional[str] = None,
    ) -> Iterable[Cliente]:
        return self._service.buscar_clientes(termo=termo)

    def get_cliente_por_id(
        self,
        cliente_id: int,
    ) -> Optional[Cliente]:
        return self._service.get_cliente_por_id(
            cliente_id=cliente_id,
        )

    def excluir_cliente(
        self,
        cliente_id: int,
    ) -> None:
        self._service.excluir_cliente(
            cliente_id=cliente_id,
        )
