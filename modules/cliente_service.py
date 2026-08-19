from typing import Iterable, Optional
import re

from database.db import (
    add_cliente,
    delete_cliente,
    get_cliente_por_id,
    get_clientes,
    update_cliente,
    ClienteTuple,
)


class ClienteService:
    def _normalize_phone(self, value: str) -> str:
        return "".join(ch for ch in (value or "").strip() if ch.isdigit() or ch == "+")

    def _normalize_email(self, email: str) -> str:
        return (email or "").strip().lower()

    def _validate_phone(self, telefone: str) -> bool:
        if not telefone:
            return True
        pattern = re.compile(r"^\+?[0-9\s\-()]{7,20}$")
        return bool(pattern.match(telefone))

    def _validate_email(self, email: str) -> bool:
        if not email:
            return True
        pattern = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
        return bool(pattern.match(email))

    def _validate_instagram(self, instagram: str) -> bool:
        if not instagram:
            return True
        pattern = re.compile(r"^@?[A-Za-z0-9._]{1,30}$")
        return bool(pattern.match(instagram))

    def validar_nome(self, nome: str) -> Optional[str]:
        """Valida apenas o nome de acordo com regras simples.

        - remove espaços extras
        - exige pelo menos 2 caracteres
        - retorna mensagem de erro ou None
        """
        nome = (nome or "").strip()
        if not nome:
            return "Digite o nome do cliente."
        if len(nome) < 2:
            return "O nome deve ter pelo menos 2 caracteres."
        return None
    def validar_cliente(self, nome: str, telefone: str = "", email: str = "", instagram: str = "", empresa: str = "", cidade: str = "", whatsapp: str = "", cliente_id: Optional[int] = None) -> Optional[str]:
        # strip inputs to remove extra spaces
        nome = (nome or "").strip()
        telefone = (telefone or "").strip()
        email = (email or "").strip()
        instagram = (instagram or "").strip()
        empresa = (empresa or "").strip()
        cidade = (cidade or "").strip()
        whatsapp = (whatsapp or "").strip()

        # validate name using dedicated method
        name_err = self.validar_nome(nome)
        if name_err:
            return name_err

        if telefone and not self._validate_phone(telefone):
            return "Telefone inválido. Use apenas dígitos, +, espaços ou - ."

        if email and not self._validate_email(email):
            return "E-mail inválido."

        if instagram and not self._validate_instagram(instagram):
            return "Instagram inválido. Deve começar opcionalmente com @ e conter letras, números, . ou _."

        # Prevent duplicates by name, telefone, whatsapp or email
        existing = get_clientes()
        nome_lower = nome.lower()
        telefone_normalized = self._normalize_phone(telefone)
        email_normalized = self._normalize_email(email)
        whatsapp_normalized = self._normalize_phone(whatsapp)

        for cliente in existing:
            cid = cliente[0]
            c_nome = (cliente[1] or "").lower()
            c_telefone = self._normalize_phone(cliente[3] or "")
            c_whatsapp = self._normalize_phone(cliente[4] or "")
            c_email = self._normalize_email(cliente[5] or "")

            if cliente_id is not None and cid == cliente_id:
                continue
            if c_nome == nome_lower:
                return "Já existe um cliente com esse nome."
            if telefone_normalized and c_telefone == telefone_normalized:
                return "Já existe um cliente com esse telefone."
            if whatsapp_normalized and c_whatsapp == whatsapp_normalized:
                return "Já existe um cliente com esse WhatsApp."
            if email_normalized and c_email == email_normalized:
                return "Já existe um cliente com esse e-mail."

        return None

    def salvar_cliente(
        self,
        nome: str,
        telefone: str,
        observacao: str,
        cliente_id: Optional[int] = None,
        email: Optional[str] = None,
        instagram: Optional[str] = None,
        empresa: Optional[str] = None,
        cidade: Optional[str] = None,
        whatsapp: Optional[str] = None,
    ) -> None:
        nome = nome.strip()
        telefone = telefone.strip()
        observacao = observacao.strip()
        email = (email or "").strip()
        instagram = (instagram or "").strip()
        empresa = (empresa or "").strip()
        cidade = (cidade or "").strip()
        whatsapp = (whatsapp or "").strip()

        error = self.validar_cliente(
            nome,
            telefone,
            email,
            instagram,
            empresa,
            cidade,
            whatsapp,
            cliente_id,
        )
        if error:
            raise ValueError(error)

        if cliente_id is None:
            add_cliente(
                nome,
                empresa or None,
                telefone or None,
                whatsapp or None,
                email or None,
                instagram or None,
                cidade or None,
                observacao or None,
            )
        else:
            updated = update_cliente(
                cliente_id,
                nome,
                empresa or None,
                telefone or None,
                whatsapp or None,
                email or None,
                instagram or None,
                cidade or None,
                observacao or None,
            )
            if updated == 0:
                raise ValueError("Cliente não encontrado para atualizar.")

    def buscar_clientes(self, termo: Optional[str] = None) -> Iterable[ClienteTuple]:
        return get_clientes(termo)

    def get_cliente_por_id(self, cliente_id: int) -> Optional[ClienteTuple]:
        return get_cliente_por_id(cliente_id)

    def excluir_cliente(self, cliente_id: int) -> None:
        deleted = delete_cliente(cliente_id)
        if deleted == 0:
            raise ValueError("Cliente não encontrado para exclusão.")
