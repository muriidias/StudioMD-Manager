import base64
import hashlib
import hmac
import json
import re
import secrets
import string
from pathlib import Path

from config import APP_DATA_DIR
from database.db import (
    Usuario,
    add_usuario,
    atualizar_recuperacao_usuario,
    atualizar_senha_usuario,
    atualizar_ultimo_acesso,
    count_usuarios_ativos,
    get_usuario_por_id,
    get_usuario_por_login,
)


class AuthError(ValueError):
    pass


class AuthService:
    ITERACOES = 310_000
    PREFERENCIAS_PATH = APP_DATA_DIR / "acesso.json"

    def possui_usuario(self) -> bool:
        return count_usuarios_ativos() > 0

    def criar_administrador(
        self,
        nome: str,
        usuario: str,
        senha: str,
        confirmar_senha: str,
    ) -> tuple[Usuario, str]:
        if self.possui_usuario():
            raise AuthError(
                "O administrador inicial já foi criado."
            )

        nome = " ".join((nome or "").strip().split())
        usuario = self._validar_usuario(usuario)
        self._validar_senha(senha, confirmar_senha)

        if len(nome) < 2:
            raise AuthError("Informe seu nome.")

        codigo = self._gerar_codigo_recuperacao()
        senha_hash, senha_salt = self._criar_hash(senha)
        recuperacao_hash, recuperacao_salt = self._criar_hash(
            self._normalizar_codigo(codigo)
        )

        usuario_id = add_usuario(
            nome=nome,
            usuario=usuario,
            senha_hash=senha_hash,
            senha_salt=senha_salt,
            recuperacao_hash=recuperacao_hash,
            recuperacao_salt=recuperacao_salt,
        )
        registro = get_usuario_por_id(usuario_id)
        if registro is None:
            raise AuthError(
                "Não foi possível concluir a criação do acesso."
            )

        self.salvar_ultimo_usuario(usuario)
        return registro, codigo

    def autenticar(
        self,
        usuario: str,
        senha: str,
    ) -> Usuario:
        usuario = (usuario or "").strip()
        senha = senha or ""
        registro = get_usuario_por_login(usuario)

        credenciais_validas = (
            registro is not None
            and registro.ativo
            and self._verificar_hash(
                senha,
                registro.senha_hash,
                registro.senha_salt,
            )
        )
        if not credenciais_validas or registro is None:
            raise AuthError("Usuário ou senha incorretos.")

        atualizar_ultimo_acesso(registro.id)
        self.salvar_ultimo_usuario(registro.usuario)
        atualizado = get_usuario_por_id(registro.id)
        return atualizado or registro

    def alterar_senha(
        self,
        usuario_id: int,
        senha_atual: str,
        nova_senha: str,
        confirmar_senha: str,
    ) -> None:
        registro = get_usuario_por_id(usuario_id)
        if registro is None or not registro.ativo:
            raise AuthError("Usuário não encontrado.")
        if not self._verificar_hash(
            senha_atual or "",
            registro.senha_hash,
            registro.senha_salt,
        ):
            raise AuthError("A senha atual está incorreta.")

        self._validar_senha(nova_senha, confirmar_senha)
        if hmac.compare_digest(
            senha_atual or "",
            nova_senha or "",
        ):
            raise AuthError(
                "A nova senha deve ser diferente da senha atual."
            )

        senha_hash, senha_salt = self._criar_hash(nova_senha)
        if atualizar_senha_usuario(
            usuario_id,
            senha_hash,
            senha_salt,
        ) == 0:
            raise AuthError("Não foi possível alterar a senha.")

    def recuperar_senha(
        self,
        usuario: str,
        codigo: str,
        nova_senha: str,
        confirmar_senha: str,
    ) -> None:
        registro = get_usuario_por_login((usuario or "").strip())
        codigo_normalizado = self._normalizar_codigo(codigo)

        recuperacao_valida = (
            registro is not None
            and registro.ativo
            and self._verificar_hash(
                codigo_normalizado,
                registro.recuperacao_hash,
                registro.recuperacao_salt,
            )
        )
        if not recuperacao_valida or registro is None:
            raise AuthError(
                "Usuário ou código de recuperação incorretos."
            )

        self._validar_senha(nova_senha, confirmar_senha)
        senha_hash, senha_salt = self._criar_hash(nova_senha)
        if atualizar_senha_usuario(
            registro.id,
            senha_hash,
            senha_salt,
        ) == 0:
            raise AuthError("Não foi possível redefinir a senha.")

    def gerar_novo_codigo(
        self,
        usuario_id: int,
        senha_atual: str,
    ) -> str:
        registro = get_usuario_por_id(usuario_id)
        if registro is None or not registro.ativo:
            raise AuthError("Usuário não encontrado.")
        if not self._verificar_hash(
            senha_atual or "",
            registro.senha_hash,
            registro.senha_salt,
        ):
            raise AuthError("A senha atual está incorreta.")

        codigo = self._gerar_codigo_recuperacao()
        codigo_hash, codigo_salt = self._criar_hash(
            self._normalizar_codigo(codigo)
        )
        if atualizar_recuperacao_usuario(
            usuario_id,
            codigo_hash,
            codigo_salt,
        ) == 0:
            raise AuthError(
                "Não foi possível gerar o novo código."
            )
        return codigo

    def carregar_ultimo_usuario(self) -> str:
        try:
            dados = json.loads(
                self.PREFERENCIAS_PATH.read_text(
                    encoding="utf-8"
                )
            )
            if isinstance(dados, dict):
                return str(dados.get("ultimo_usuario", "")).strip()
        except (OSError, ValueError, TypeError):
            pass
        return ""

    def salvar_ultimo_usuario(self, usuario: str) -> None:
        APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
        try:
            self.PREFERENCIAS_PATH.write_text(
                json.dumps(
                    {"ultimo_usuario": (usuario or "").strip()},
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        except OSError:
            pass

    @staticmethod
    def _validar_usuario(usuario: str) -> str:
        usuario = (usuario or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9._-]{3,30}", usuario):
            raise AuthError(
                "O usuário deve ter de 3 a 30 caracteres e usar "
                "somente letras, números, ponto, traço ou _."
            )
        return usuario

    @staticmethod
    def _validar_senha(
        senha: str,
        confirmar_senha: str,
    ) -> None:
        senha = senha or ""
        if senha != (confirmar_senha or ""):
            raise AuthError("As senhas não são iguais.")
        if len(senha) < 8:
            raise AuthError(
                "A senha deve ter pelo menos 8 caracteres."
            )
        if not any(char.isalpha() for char in senha):
            raise AuthError(
                "Inclua pelo menos uma letra na senha."
            )
        if not any(char.isdigit() for char in senha):
            raise AuthError(
                "Inclua pelo menos um número na senha."
            )

    @classmethod
    def _criar_hash(
        cls,
        segredo: str,
    ) -> tuple[str, str]:
        salt = secrets.token_bytes(16)
        resultado = hashlib.pbkdf2_hmac(
            "sha256",
            segredo.encode("utf-8"),
            salt,
            cls.ITERACOES,
        )
        return (
            base64.urlsafe_b64encode(resultado).decode("ascii"),
            base64.urlsafe_b64encode(salt).decode("ascii"),
        )

    @classmethod
    def _verificar_hash(
        cls,
        segredo: str,
        hash_salvo: str,
        salt_salvo: str,
    ) -> bool:
        try:
            salt = base64.urlsafe_b64decode(
                salt_salvo.encode("ascii")
            )
            esperado = base64.urlsafe_b64decode(
                hash_salvo.encode("ascii")
            )
        except (ValueError, TypeError):
            return False

        atual = hashlib.pbkdf2_hmac(
            "sha256",
            segredo.encode("utf-8"),
            salt,
            cls.ITERACOES,
        )
        return hmac.compare_digest(atual, esperado)

    @staticmethod
    def _normalizar_codigo(codigo: str) -> str:
        return re.sub(
            r"[^A-Z0-9]",
            "",
            (codigo or "").upper(),
        )

    @staticmethod
    def _gerar_codigo_recuperacao() -> str:
        alfabeto = string.ascii_uppercase + string.digits
        blocos = [
            "".join(secrets.choice(alfabeto) for _ in range(4))
            for _ in range(3)
        ]
        return "MD-" + "-".join(blocos)


__all__ = ["AuthError", "AuthService"]
