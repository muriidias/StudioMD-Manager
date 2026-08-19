from typing import Iterable, Optional

from database.db import Orcamento
from modules.orcamento_service import OrcamentoService


class OrcamentoController:
    def __init__(
        self,
        service: OrcamentoService,
    ) -> None:
        self._service = service

    def salvar_orcamento(
        self,
        cliente_id: int,
        servicos: list[dict],
        desconto: float = 0.0,
        descricao: Optional[str] = None,
        prazo: Optional[str] = None,
        validade: Optional[str] = None,
        forma_pagamento: Optional[str] = None,
        observacoes: Optional[str] = None,
        status: str = "Rascunho",
        orcamento_id: Optional[int] = None,
    ) -> int:
        return self._service.salvar_orcamento(
            cliente_id=cliente_id,
            servicos=servicos,
            desconto=desconto,
            descricao=descricao,
            prazo=prazo,
            validade=validade,
            forma_pagamento=forma_pagamento,
            observacoes=observacoes,
            status=status,
            orcamento_id=orcamento_id,
        )

    def buscar_orcamentos(
        self,
        termo: Optional[str] = None,
    ) -> Iterable[Orcamento]:
        return self._service.buscar_orcamentos(
            termo=termo,
        )

    def get_orcamento_por_id(
        self,
        orcamento_id: int,
    ) -> Optional[Orcamento]:
        return self._service.get_orcamento_por_id(
            orcamento_id=orcamento_id,
        )

    def duplicar_orcamento(
        self,
        orcamento_id: int,
    ) -> int:
        return self._service.duplicar_orcamento(
            orcamento_id=orcamento_id,
        )

    def aprovar_orcamento(
        self,
        orcamento_id: int,
        aceito_por: str = "Cliente",
    ) -> int:
        return self._service.aprovar_orcamento(
            orcamento_id=orcamento_id,
            aceito_por=aceito_por,
        )

    def buscar_versoes(self, orcamento_id: int):
        return self._service.buscar_versoes(
            orcamento_id=orcamento_id,
        )

    def gerar_pdf(
        self,
        orcamento_id: int,
        destino: Optional[str] = None,
        logo_path: Optional[str] = None,
    ) -> str:
        return self._service.gerar_pdf(
            orcamento_id=orcamento_id,
            destino=destino,
            logo_path=logo_path,
        )

    def criar_pedido_a_partir_do_orcamento(
        self,
        orcamento_id: int,
    ) -> int:
        return (
            self._service
            .criar_pedido_a_partir_do_orcamento(
                orcamento_id=orcamento_id,
            )
        )


__all__ = ["OrcamentoController"]
