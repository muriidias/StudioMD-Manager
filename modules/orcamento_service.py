import json
import re
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional

from database.db import (
    add_orcamento,
    add_pedido,
    delete_orcamento,
    duplicate_orcamento,
    get_cliente_por_id,
    get_next_orcamento_numero,
    get_next_pedido_numero,
    get_orcamento_por_id,
    get_orcamento_versoes,
    get_orcamentos,
    get_pedido_por_orcamento_id,
    registrar_aceite_orcamento,
    update_orcamento,
    Orcamento,
)
from modules.pix_service import gerar_qr_pix
from modules.settings_service import SettingsService

STATUS_CHOICES = [
    "Rascunho",
    "Enviado",
    "Aguardando resposta",
    "Aprovado",
    "Recusado",
    "Expirado",
]

PAYMENT_METHODS = [
    "Dinheiro",
    "Cartão de crédito",
    "Cartão de débito",
    "PIX",
    "Transferência",
    "Cheque",
    "Boleto",
    "Outro",
]


class OrcamentoService:
    def _normalize_text(self, value: Optional[str]) -> str:
        return (value or "").strip()

    def _validate_number(self, value: str) -> bool:
        if not value:
            return False
        return bool(re.match(r"^[A-Za-z0-9\-]+$", value))

    def validar_orcamento(
        self,
        cliente_id: Optional[int],
        servicos: List[dict],
        desconto: float,
        prazo: str,
        validade: str,
        forma_pagamento: str,
        status: str,
        orcamento_id: Optional[int] = None,
    ) -> Optional[str]:
        if cliente_id is None:
            return "Selecione um cliente para o orçamento."

        if not servicos:
            return "Adicione ao menos um serviço no orçamento."

        for index, item in enumerate(servicos, start=1):
            nome = (item.get("servico") or "").strip()
            quantidade = item.get("quantidade")
            valor_unitario = item.get("valor_unitario")

            if not nome:
                return f"O serviço {index} precisa de uma descrição."
            if quantidade is None or quantidade <= 0:
                return f"A quantidade do serviço {index} deve ser maior que zero."
            if valor_unitario is None or valor_unitario < 0:
                return f"O valor unitário do serviço {index} é inválido."

        if desconto < 0:
            return "O desconto não pode ser negativo."

        if status not in STATUS_CHOICES:
            return "Status de orçamento inválido."

        if forma_pagamento and len(forma_pagamento) > 64:
            return "A forma de pagamento deve ter no máximo 64 caracteres."

        if prazo and len(prazo) > 64:
            return "O prazo deve ter no máximo 64 caracteres."

        if validade and len(validade) > 64:
            return "A validade deve ter no máximo 64 caracteres."

        return None

    def _compute_totals(self, servicos: List[dict], desconto: float) -> tuple[int, float, float]:
        quantidade_total = 0
        gross_total = 0.0
        for item in servicos:
            quantidade_total += int(item.get("quantidade", 0))
            gross_total += float(item.get("quantidade", 0)) * float(item.get("valor_unitario", 0.0))

        valor_total = max(0.0, gross_total - desconto)
        valor_unitario = gross_total / quantidade_total if quantidade_total else 0.0
        return quantidade_total, round(valor_unitario, 2), round(valor_total, 2)

    def salvar_orcamento(
        self,
        cliente_id: int,
        servicos: List[dict],
        desconto: float = 0.0,
        descricao: Optional[str] = None,
        prazo: Optional[str] = None,
        validade: Optional[str] = None,
        forma_pagamento: Optional[str] = None,
        observacoes: Optional[str] = None,
        status: str = "Rascunho",
        orcamento_id: Optional[int] = None,
    ) -> int:
        cliente = get_cliente_por_id(cliente_id)
        if cliente is None:
            raise ValueError("Cliente não encontrado para o orçamento.")

        servicos = [
            {
                "servico": (item.get("servico") or "").strip(),
                "quantidade": int(item.get("quantidade", 0)),
                "valor_unitario": float(item.get("valor_unitario", 0.0)),
            }
            for item in servicos
        ]

        desconto = float(desconto or 0.0)
        descricao = self._normalize_text(descricao)
        prazo = self._normalize_text(prazo)
        validade = self._normalize_text(validade)
        forma_pagamento = self._normalize_text(forma_pagamento)
        observacoes = self._normalize_text(observacoes)
        status = self._normalize_text(status) or "Rascunho"

        error = self.validar_orcamento(
            cliente_id,
            servicos,
            desconto,
            prazo,
            validade,
            forma_pagamento,
            status,
            orcamento_id,
        )
        if error:
            raise ValueError(error)

        quantidade, valor_unitario, valor_total = self._compute_totals(servicos, desconto)

        if orcamento_id is None:
            numero = get_next_orcamento_numero()
            return add_orcamento(
                numero,
                cliente_id,
                servicos,
                descricao,
                quantidade,
                valor_unitario,
                desconto,
                valor_total,
                prazo,
                validade,
                forma_pagamento,
                observacoes,
                status,
            )

        updated = update_orcamento(
            orcamento_id,
            cliente_id,
            servicos,
            descricao,
            quantidade,
            valor_unitario,
            desconto,
            valor_total,
            prazo,
            validade,
            forma_pagamento,
            observacoes,
            status,
        )
        if updated == 0:
            raise ValueError("Orçamento não encontrado para atualização.")
        return updated

    def buscar_orcamentos(self, termo: Optional[str] = None) -> Iterable[Orcamento]:
        return get_orcamentos(termo)

    def get_orcamento_por_id(self, orcamento_id: int) -> Optional[Orcamento]:
        return get_orcamento_por_id(orcamento_id)

    def buscar_versoes(self, orcamento_id: int):
        return get_orcamento_versoes(orcamento_id)

    def duplicar_orcamento(self, orcamento_id: int) -> int:
        orcamento = self.get_orcamento_por_id(orcamento_id)
        if orcamento is None:
            raise ValueError("Orçamento não encontrado para duplicar.")
        return duplicate_orcamento(orcamento)

    def aprovar_orcamento(
        self,
        orcamento_id: int,
        aceito_por: str = "Cliente",
    ) -> int:
        orcamento = self.get_orcamento_por_id(orcamento_id)
        if orcamento is None:
            raise ValueError("Orçamento não encontrado.")

        if orcamento.status != "Aprovado" or not orcamento.aceito_em:
            updated = registrar_aceite_orcamento(
                orcamento_id=orcamento_id,
                aceito_por=aceito_por,
            )
            if updated == 0:
                raise ValueError("Falha ao aprovar o orçamento.")

        return self.criar_pedido_a_partir_do_orcamento(
            orcamento_id
        )

    def gerar_pdf(
        self,
        orcamento_id: int,
        destino: Optional[str] = None,
        logo_path: Optional[str] = None,
    ) -> str:
        from fpdf import FPDF

        orcamento = self.get_orcamento_por_id(
            orcamento_id
        )
        if orcamento is None:
            raise ValueError(
                "Orçamento não encontrado para gerar PDF."
            )
        cliente = get_cliente_por_id(orcamento.cliente_id)
        settings_service = SettingsService()
        settings = settings_service.carregar()

        def safe_name(value: str, fallback: str) -> str:
            name = re.sub(
                r'[<>:"/\\|?*]+',
                "_",
                str(value or "").strip(),
            )
            name = name.strip(" .")
            return name or fallback

        if destino:
            output_path = Path(destino).resolve()
        else:
            client_name = safe_name(
                orcamento.cliente_nome,
                "Cliente",
            )
            budget_number = safe_name(
                orcamento.numero,
                str(orcamento.id),
            )
            current_year = str(datetime.now().year)

            output_directory = (
                Path(settings["pdf_pasta"]).expanduser()
                / current_year
                / client_name
            )

            output_path = (
                output_directory
                / (
                    f"Orçamento {budget_number} "
                    f"v{orcamento.versao} - "
                    f"{client_name}.pdf"
                )
            ).resolve()

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        def pdf_text(value) -> str:
            """
            As fontes internas do FPDF usam Latin-1.
            Caracteres não suportados são substituídos,
            impedindo que a geração do PDF seja interrompida.
            """
            return (
                str(value or "")
                .encode("latin-1", errors="replace")
                .decode("latin-1")
            )

        def format_currency(value: float) -> str:
            formatted = f"{float(value or 0.0):,.2f}"
            formatted = (
                formatted
                .replace(",", "TEMP")
                .replace(".", ",")
                .replace("TEMP", ".")
            )
            return f"R$ {formatted}"

        def hex_to_rgb(value: str) -> tuple[int, int, int]:
            color = str(value or "#2563EB").strip().lstrip("#")
            if not re.fullmatch(r"[0-9A-Fa-f]{6}", color):
                color = "2563EB"
            return tuple(
                int(color[index:index + 2], 16)
                for index in (0, 2, 4)
            )

        primary_rgb = hex_to_rgb(
            settings.get("pdf_cor_primaria", "#2563EB")
        )

        def format_date(value) -> str:
            text = str(value or "").strip()

            for date_format in (
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%d",
                "%d/%m/%Y",
            ):
                try:
                    parsed = datetime.strptime(
                        text,
                        date_format,
                    )
                    return parsed.strftime("%d/%m/%Y")
                except ValueError:
                    continue

            return pdf_text(text or "-")

        def short_text(value, limit: int = 48) -> str:
            text = pdf_text(value).strip()

            if len(text) <= limit:
                return text

            return f"{text[:limit - 3]}..."

        class StudioBudgetPDF(FPDF):
            def __init__(self, logo_file=None):
                super().__init__(
                    orientation="P",
                    unit="mm",
                    format="A4",
                )
                self.logo_file = logo_file

            def header(self):
                self.set_fill_color(15, 23, 42)
                self.rect(0, 0, 210, 38, "F")

                if (
                    self.logo_file is not None
                    and self.logo_file.exists()
                ):
                    try:
                        self.image(
                            str(self.logo_file),
                            x=15,
                            y=7,
                            w=28,
                        )
                    except (OSError, ValueError):
                        pass

                self.set_xy(120, 8)
                self.set_text_color(255, 255, 255)
                self.set_font("Helvetica", "B", 18)
                self.cell(
                    75,
                    9,
                    pdf_text(
                        settings.get(
                            "empresa_nome",
                            "Studio MD",
                        ).upper()
                    ),
                    align="R",
                    ln=True,
                )

                self.set_x(120)
                self.set_text_color(148, 163, 184)
                self.set_font("Helvetica", "", 9)
                self.cell(
                    75,
                    5,
                    pdf_text(
                        settings.get(
                            "empresa_subtitulo",
                            "Design e soluções visuais",
                        )
                    ),
                    align="R",
                    ln=True,
                )
                self.set_y(46)

            def footer(self):
                self.set_y(-17)
                self.set_draw_color(203, 213, 225)
                self.line(
                    15,
                    self.get_y(),
                    195,
                    self.get_y(),
                )
                self.ln(3)
                self.set_text_color(100, 116, 139)
                self.set_font("Helvetica", "", 8)
                self.cell(
                    90,
                    5,
                    pdf_text(
                        " | ".join(
                            item
                            for item in (
                                settings.get("whatsapp", ""),
                                settings.get("email", ""),
                                settings.get("instagram", ""),
                            )
                            if item
                        )
                        or (
                            f"StudioMD Manager - "
                            f"{orcamento.numero}"
                        )
                    ),
                    align="L",
                )
                self.cell(
                    100,
                    5,
                    pdf_text(
                        f"Página {self.page_no()}"
                    ),
                    align="R",
                )

        logo_file = None
        if logo_path:
            candidate = Path(logo_path)
            if candidate.exists():
                logo_file = candidate
        if logo_file is None:
            logo_file = settings_service.obter_logo()

        qr_path = None
        if (
            settings.get("pix_qr_ativo")
            and str(settings.get("pix_chave", "")).strip()
        ):
            qr_path = (
                output_path.parent
                / f".pix_{orcamento.id}_{orcamento.versao}.png"
            )
            gerar_qr_pix(
                output_path=qr_path,
                chave=str(settings.get("pix_chave", "")),
                nome=str(
                    settings.get("pix_nome")
                    or settings.get("empresa_nome")
                    or "STUDIO MD"
                ),
                cidade=str(
                    settings.get("pix_cidade")
                    or settings.get("cidade")
                    or "BRASIL"
                ),
                valor=float(orcamento.valor_total or 0.0),
                identificador=orcamento.numero,
            )

        pdf = StudioBudgetPDF(logo_file=logo_file)
        pdf.set_auto_page_break(
            auto=True,
            margin=24,
        )
        pdf.set_title(
            pdf_text(
                f"Orçamento {orcamento.numero} "
                f"v{orcamento.versao}"
            )
        )
        pdf.set_author("Studio MD")
        pdf.add_page()

        def draw_repeat_header() -> None:
            pdf.set_fill_color(15, 23, 42)
            pdf.rect(0, 0, 210, 38, "F")
            if logo_file is not None and logo_file.exists():
                try:
                    pdf.image(
                        str(logo_file),
                        x=15,
                        y=7,
                        w=28,
                    )
                except (OSError, ValueError):
                    pass
            pdf.set_xy(120, 8)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Helvetica", "B", 18)
            pdf.cell(
                75,
                9,
                pdf_text(
                    settings.get(
                        "empresa_nome",
                        "Studio MD",
                    ).upper()
                ),
                align="R",
                ln=True,
            )
            pdf.set_x(120)
            pdf.set_text_color(148, 163, 184)
            pdf.set_font("Helvetica", "", 9)
            pdf.cell(
                75,
                5,
                pdf_text(
                    settings.get(
                        "empresa_subtitulo",
                        "Design e soluções visuais",
                    )
                ),
                align="R",
                ln=True,
            )
            pdf.set_y(46)

        draw_repeat_header()
        pdf.set_xy(15, 47)
        pdf.set_text_color(100, 116, 139)
        pdf.set_font("Helvetica", "B", 8)
        pdf.cell(
            100,
            5,
            pdf_text("PROPOSTA COMERCIAL"),
            ln=True,
        )

        pdf.set_x(15)
        pdf.set_text_color(15, 23, 42)
        pdf.set_font("Helvetica", "B", 21)
        pdf.cell(
            125,
            10,
            pdf_text(
                f"Orçamento {orcamento.numero} "
                f"- versão {orcamento.versao}"
            ),
        )

        status = pdf_text(
            orcamento.status or "Rascunho"
        ).upper()
        normalized_status = (
            orcamento.status or ""
        ).strip().casefold()

        if normalized_status == "aprovado":
            pdf.set_fill_color(220, 252, 231)
            pdf.set_text_color(22, 101, 52)
        elif normalized_status in {
            "recusado",
            "expirado",
        }:
            pdf.set_fill_color(254, 226, 226)
            pdf.set_text_color(153, 27, 27)
        else:
            pdf.set_fill_color(254, 243, 199)
            pdf.set_text_color(146, 64, 14)

        pdf.set_font("Helvetica", "B", 8)
        pdf.cell(
            50,
            8,
            status,
            align="C",
            fill=True,
            ln=True,
        )

        card_y = 65
        pdf.set_fill_color(248, 250, 252)
        pdf.set_draw_color(226, 232, 240)
        pdf.rect(15, card_y, 180, 36, "DF")

        client_display = orcamento.cliente_nome
        if cliente is not None and cliente.empresa:
            client_display = (
                f"{orcamento.cliente_nome} - {cliente.empresa}"
            )

        info_columns = (
            (
                20,
                "CLIENTE",
                client_display,
            ),
            (
                105,
                "EMISSÃO",
                format_date(orcamento.criado_em),
            ),
            (
                153,
                "VALIDADE",
                orcamento.validade or "-",
            ),
        )

        for x_position, label, value in info_columns:
            pdf.set_xy(x_position, card_y + 6)
            pdf.set_text_color(100, 116, 139)
            pdf.set_font("Helvetica", "B", 7)
            pdf.cell(
                42,
                4,
                pdf_text(label),
                ln=True,
            )
            pdf.set_x(x_position)
            pdf.set_text_color(15, 23, 42)
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(
                (
                    78
                    if label == "CLIENTE"
                    else 38
                ),
                7,
                short_text(
                    value,
                    34 if label == "CLIENTE" else 16,
                ),
            )

        client_contacts = []
        if cliente is not None:
            if cliente.whatsapp or cliente.telefone:
                client_contacts.append(
                    f"Contato: {cliente.whatsapp or cliente.telefone}"
                )
            if cliente.email:
                client_contacts.append(f"E-mail: {cliente.email}")
        if client_contacts:
            pdf.set_xy(20, card_y + 25)
            pdf.set_text_color(100, 116, 139)
            pdf.set_font("Helvetica", "", 8)
            pdf.cell(
                170,
                5,
                short_text(" | ".join(client_contacts), 85),
            )

        pdf.set_y(card_y + 42)
        if orcamento.descricao:
            pdf.set_text_color(100, 116, 139)
            pdf.set_font("Helvetica", "B", 8)
            pdf.cell(
                0,
                5,
                pdf_text("SOBRE ESTE ORÇAMENTO"),
                ln=True,
            )
            pdf.set_text_color(30, 41, 59)
            pdf.set_font("Helvetica", "B", 10)
            pdf.multi_cell(
                0,
                6,
                pdf_text(orcamento.descricao),
            )

        pdf.ln(4)

        widths = (85, 24, 38, 43)
        headers = (
            "Produto ou serviço",
            "Qtd.",
            "Valor unit.",
            "Subtotal",
        )

        def draw_table_header() -> None:
            pdf.set_fill_color(*primary_rgb)
            pdf.set_draw_color(*primary_rgb)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Helvetica", "B", 9)

            for width, header in zip(widths, headers):
                pdf.cell(
                    width,
                    9,
                    pdf_text(header),
                    border=1,
                    align=(
                        "L"
                        if header == "Produto ou serviço"
                        else "C"
                    ),
                    fill=True,
                )
            pdf.ln()

        draw_table_header()

        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(15, 23, 42)

        for index, item in enumerate(
            orcamento.servicos
        ):
            quantidade = float(
                item.get("quantidade", 0) or 0
            )
            valor_unitario = float(
                item.get("valor_unitario", 0) or 0
            )
            subtotal = quantidade * valor_unitario

            if pdf.get_y() + 12 > pdf.page_break_trigger:
                pdf.add_page()
                # Mantém a identidade visual também nas páginas seguintes.
                # Algumas versões do FPDF não chamam o cabeçalho personalizado
                # durante esta quebra manual.
                draw_repeat_header()
                pdf.set_text_color(100, 116, 139)
                pdf.set_font("Helvetica", "B", 8)
                pdf.cell(
                    0,
                    5,
                    pdf_text(
                        f"ITENS DO ORÇAMENTO "
                        f"{orcamento.numero}"
                    ),
                    ln=True,
                )
                pdf.ln(2)
                draw_table_header()
                pdf.set_font("Helvetica", "", 9)
                pdf.set_text_color(15, 23, 42)

            if index % 2 == 0:
                pdf.set_fill_color(241, 245, 249)
            else:
                pdf.set_fill_color(255, 255, 255)
            pdf.set_draw_color(203, 213, 225)

            pdf.cell(
                widths[0],
                9,
                short_text(
                    item.get("servico", "")
                ),
                border=1,
                fill=True,
            )
            pdf.cell(
                widths[1],
                9,
                pdf_text(
                    f"{quantidade:g}"
                ),
                border=1,
                align="C",
                fill=True,
            )
            pdf.cell(
                widths[2],
                9,
                pdf_text(
                    format_currency(
                        valor_unitario
                    )
                ),
                border=1,
                align="R",
                fill=True,
            )
            pdf.cell(
                widths[3],
                9,
                pdf_text(
                    format_currency(subtotal)
                ),
                border=1,
                align="R",
                fill=True,
            )
            pdf.ln()

        pdf.ln(6)
        pdf.set_fill_color(15, 23, 42)
        pdf.set_draw_color(15, 23, 42)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(
            120,
            12,
            pdf_text("VALOR TOTAL"),
            border=1,
            fill=True,
        )
        pdf.cell(
            70,
            12,
            pdf_text(
                format_currency(
                    orcamento.valor_total
                )
            ),
            border=1,
            align="R",
            fill=True,
            ln=True,
        )

        pdf.ln(8)

        details = (
            (
                "Prazo",
                orcamento.prazo or "-",
            ),
            (
                "Validade",
                orcamento.validade or "-",
            ),
            (
                "Forma de pagamento",
                orcamento.forma_pagamento or "-",
            ),
        )

        detail_y = pdf.get_y()
        detail_width = 58
        detail_gap = 8

        for index, (label, value) in enumerate(details):
            detail_x = (
                15
                + index * (detail_width + detail_gap)
            )

            pdf.set_fill_color(248, 250, 252)
            pdf.set_draw_color(226, 232, 240)
            pdf.rect(
                detail_x,
                detail_y,
                detail_width,
                23,
                "DF",
            )

            pdf.set_xy(
                detail_x + 4,
                detail_y + 4,
            )
            pdf.set_text_color(100, 116, 139)
            pdf.set_font("Helvetica", "B", 7)
            pdf.cell(
                detail_width - 8,
                4,
                pdf_text(label.upper()),
                ln=True,
            )

            pdf.set_x(detail_x + 4)
            pdf.set_text_color(15, 23, 42)
            pdf.set_font("Helvetica", "B", 9)
            pdf.cell(
                detail_width - 8,
                7,
                short_text(value, 24),
            )

        terms = (
            f"Revisões incluídas: "
            f"{settings.get('revisoes_inclusas', '2')} | "
            f"Sinal para início: "
            f"{settings.get('sinal_percentual', '50')}%."
        )
        policy = str(
            settings.get("politica_cancelamento", "")
        ).strip()
        combined_notes = (
            f"{orcamento.observacoes or '-'} "
            f"{terms} {policy}"
        ).strip()

        pdf.set_y(detail_y + 30)
        pdf.set_fill_color(248, 250, 252)
        pdf.set_draw_color(226, 232, 240)
        observations_y = pdf.get_y()
        pdf.rect(
            15,
            observations_y,
            190,
            34,
            "DF",
        )
        pdf.set_xy(20, observations_y + 5)
        pdf.set_text_color(100, 116, 139)
        pdf.set_font("Helvetica", "B", 7)
        pdf.cell(
            0,
            4,
            pdf_text("OBSERVAÇÕES E CONDIÇÕES"),
            ln=True,
        )
        pdf.set_x(20)
        pdf.set_text_color(30, 41, 59)
        pdf.set_font("Helvetica", "", 9)
        pdf.multi_cell(
            180,
            4.5,
            short_text(
                combined_notes,
                210,
            ),
        )

        pdf.set_y(observations_y + 39)
        if qr_path is not None and qr_path.exists():
            if pdf.get_y() + 40 > pdf.page_break_trigger:
                pdf.add_page()
                draw_repeat_header()
                pdf.set_y(50)
            pix_y = pdf.get_y()
            pdf.set_fill_color(240, 253, 250)
            pdf.set_draw_color(167, 243, 208)
            pdf.rect(15, pix_y, 190, 38, "DF")
            pdf.image(
                str(qr_path),
                x=20,
                y=pix_y + 4,
                w=30,
                h=30,
            )
            pdf.set_xy(57, pix_y + 7)
            pdf.set_text_color(6, 95, 70)
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(
                135,
                6,
                pdf_text("PAGAMENTO VIA PIX"),
                ln=True,
            )
            pdf.set_x(57)
            pdf.set_text_color(30, 41, 59)
            pdf.set_font("Helvetica", "", 8)
            pdf.multi_cell(
                135,
                5,
                pdf_text(
                    "Escaneie o QR Code para pagar o valor "
                    f"de {format_currency(orcamento.valor_total)}. "
                    f"Chave: {settings.get('pix_chave', '')}"
                ),
            )
            pdf.set_y(pix_y + 45)

        if orcamento.aceito_em:
            if pdf.get_y() + 16 > pdf.page_break_trigger:
                pdf.add_page()
                draw_repeat_header()
                pdf.set_y(50)
            pdf.set_fill_color(220, 252, 231)
            pdf.set_draw_color(134, 239, 172)
            accepted_y = pdf.get_y()
            pdf.rect(15, accepted_y, 190, 14, "DF")
            pdf.set_xy(20, accepted_y + 4)
            pdf.set_text_color(22, 101, 52)
            pdf.set_font("Helvetica", "B", 8)
            pdf.cell(
                180,
                5,
                pdf_text(
                    "ACEITE REGISTRADO - "
                    f"{orcamento.aceito_por or 'Cliente'} - "
                    f"{format_date(orcamento.aceito_em)}"
                ),
                align="C",
            )
            pdf.set_y(accepted_y + 19)

        if pdf.get_y() < 235:
            signature_y = max(
                pdf.get_y() + 8,
                214,
            )
            pdf.set_draw_color(148, 163, 184)
            pdf.line(
                22,
                signature_y,
                88,
                signature_y,
            )
            pdf.line(
                122,
                signature_y,
                188,
                signature_y,
            )
            pdf.set_text_color(100, 116, 139)
            pdf.set_font("Helvetica", "", 8)
            pdf.set_xy(22, signature_y + 2)
            pdf.cell(
                66,
                5,
                pdf_text("Studio MD"),
                align="C",
            )
            pdf.set_xy(122, signature_y + 2)
            pdf.cell(
                66,
                5,
                pdf_text("Aceite do cliente"),
                align="C",
            )

        try:
            pdf.output(str(output_path))
        finally:
            if qr_path is not None:
                try:
                    qr_path.unlink(missing_ok=True)
                except OSError:
                    pass
        return str(output_path)

    def criar_pedido_a_partir_do_orcamento(self, orcamento_id: int) -> int:
        orcamento = self.get_orcamento_por_id(orcamento_id)
        if orcamento is None:
            raise ValueError("Orçamento não encontrado para conversão.")
        if orcamento.status != "Aprovado":
            raise ValueError("Somente orçamentos aprovados podem ser convertidos em pedido.")

        existing_order = get_pedido_por_orcamento_id(orcamento_id)
        if existing_order is not None:
            return existing_order.id

        pedido_numero = get_next_pedido_numero()
        pedido_id = add_pedido(
            pedido_numero=pedido_numero,
            orcamento_id=orcamento.id,
            orcamento_numero=orcamento.numero,
            cliente_id=orcamento.cliente_id,
            cliente_nome=orcamento.cliente_nome,
            descricao=orcamento.descricao,
            servicos=orcamento.servicos,
            valor_total=orcamento.valor_total,
            valor_recebido=0.0,
            saldo_pendente=orcamento.valor_total,
            prazo=orcamento.prazo,
            status="Aguardando pagamento",
            observacoes=orcamento.observacoes,
            checklist=[],
        )
        return pedido_id
