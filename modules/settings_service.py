import json
import re
import shutil
from pathlib import Path
from typing import Any

from config import APP_DATA_DIR, resource_path


SETTINGS_PATH = APP_DATA_DIR / "configuracoes.json"
CUSTOM_ASSETS_DIR = APP_DATA_DIR / "assets"

DEFAULT_SETTINGS: dict[str, Any] = {
    "empresa_nome": "Studio MD",
    "empresa_subtitulo": "Design e soluções visuais",
    "whatsapp": "",
    "email": "",
    "instagram": "",
    "cidade": "",
    "endereco": "",
    "logo_path": "",
    "pdf_cor_primaria": "#2563EB",
    "pdf_pasta": str(
        Path.home()
        / "Documents"
        / "StudioMD Manager"
        / "Orçamentos"
    ),
    "revisoes_inclusas": "2",
    "sinal_percentual": "50",
    "politica_cancelamento": (
        "O sinal reserva a agenda e não é reembolsável "
        "após o início do trabalho."
    ),
    "pix_chave": "",
    "pix_nome": "STUDIO MD",
    "pix_cidade": "",
    "pix_qr_ativo": True,
}


class SettingsService:
    def carregar(self) -> dict[str, Any]:
        APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
        settings = dict(DEFAULT_SETTINGS)
        if SETTINGS_PATH.exists():
            try:
                saved = json.loads(
                    SETTINGS_PATH.read_text(encoding="utf-8")
                )
                if isinstance(saved, dict):
                    settings.update(saved)
            except (OSError, ValueError, TypeError):
                pass
        return settings

    def salvar(self, values: dict[str, Any]) -> dict[str, Any]:
        settings = self.carregar()
        settings.update(values)

        color = str(
            settings.get("pdf_cor_primaria", "")
        ).strip().upper()
        if not re.fullmatch(r"#[0-9A-F]{6}", color):
            raise ValueError(
                "A cor principal deve estar no formato #2563EB."
            )
        settings["pdf_cor_primaria"] = color

        company_name = str(
            settings.get("empresa_nome", "")
        ).strip()
        if not company_name:
            raise ValueError("Informe o nome da empresa.")
        settings["empresa_nome"] = company_name

        pdf_directory = Path(
            str(settings.get("pdf_pasta", "")).strip()
            or DEFAULT_SETTINGS["pdf_pasta"]
        ).expanduser()
        pdf_directory.mkdir(parents=True, exist_ok=True)
        settings["pdf_pasta"] = str(pdf_directory.resolve())

        for integer_key in (
            "revisoes_inclusas",
            "sinal_percentual",
        ):
            raw = str(settings.get(integer_key, "")).strip()
            if not raw.isdigit():
                raise ValueError(
                    "Revisões e percentual do sinal "
                    "devem conter somente números."
                )
            settings[integer_key] = raw

        signal = int(settings["sinal_percentual"])
        if signal < 0 or signal > 100:
            raise ValueError(
                "O percentual do sinal deve ficar entre 0 e 100."
            )

        settings["pix_qr_ativo"] = bool(
            settings.get("pix_qr_ativo", False)
        )

        APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
        SETTINGS_PATH.write_text(
            json.dumps(
                settings,
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        return settings

    def importar_logo(self, source: str) -> str:
        source_path = Path(source).expanduser().resolve()
        if not source_path.exists():
            raise ValueError("O arquivo da logo não foi encontrado.")
        if source_path.suffix.casefold() not in {
            ".png",
            ".jpg",
            ".jpeg",
        }:
            raise ValueError(
                "Escolha uma imagem PNG, JPG ou JPEG."
            )

        CUSTOM_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
        destination = (
            CUSTOM_ASSETS_DIR
            / f"logo{source_path.suffix.casefold()}"
        )
        shutil.copy2(source_path, destination)
        return str(destination)

    def obter_logo(self) -> Path | None:
        settings = self.carregar()
        custom_logo_value = str(
            settings.get("logo_path", "")
        ).strip()
        if custom_logo_value:
            custom_logo = Path(custom_logo_value)
            if custom_logo.is_file():
                return custom_logo

        assets_dir = resource_path("assets")
        if not assets_dir.exists():
            return None
        return (
            next(assets_dir.glob("*logo*.png"), None)
            or next(assets_dir.glob("*.png"), None)
        )
