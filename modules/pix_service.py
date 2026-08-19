import re
import unicodedata
from pathlib import Path


def _tlv(identifier: str, value: str) -> str:
    return f"{identifier}{len(value):02d}{value}"


def _plain_text(value: str, limit: int) -> str:
    normalized = unicodedata.normalize(
        "NFKD",
        str(value or ""),
    )
    ascii_text = normalized.encode(
        "ascii",
        errors="ignore",
    ).decode("ascii")
    ascii_text = re.sub(
        r"[^A-Za-z0-9 .]",
        "",
        ascii_text,
    )
    return ascii_text.upper().strip()[:limit] or "NAO INFORMADO"


def _crc16(payload: str) -> str:
    result = 0xFFFF
    for byte in payload.encode("utf-8"):
        result ^= byte << 8
        for _ in range(8):
            if result & 0x8000:
                result = (result << 1) ^ 0x1021
            else:
                result <<= 1
            result &= 0xFFFF
    return f"{result:04X}"


def criar_payload_pix(
    chave: str,
    nome: str,
    cidade: str,
    valor: float | None = None,
    identificador: str = "***",
    descricao: str = "ORCAMENTO STUDIO MD",
) -> str:
    chave = str(chave or "").strip()
    if not chave:
        raise ValueError("Cadastre uma chave PIX nas Configurações.")

    merchant_account = (
        _tlv("00", "BR.GOV.BCB.PIX")
        + _tlv("01", chave)
    )
    if descricao:
        merchant_account += _tlv(
            "02",
            _plain_text(descricao, 50),
        )

    payload = (
        _tlv("00", "01")
        + _tlv("01", "12")
        + _tlv("26", merchant_account)
        + _tlv("52", "0000")
        + _tlv("53", "986")
    )

    if valor is not None and float(valor) > 0:
        payload += _tlv("54", f"{float(valor):.2f}")

    payload += (
        _tlv("58", "BR")
        + _tlv("59", _plain_text(nome, 25))
        + _tlv("60", _plain_text(cidade, 15))
        + _tlv(
            "62",
            _tlv(
                "05",
                _plain_text(identificador, 25),
            ),
        )
    )

    payload_with_crc_identifier = payload + "6304"
    return payload_with_crc_identifier + _crc16(
        payload_with_crc_identifier
    )


def gerar_qr_pix(
    output_path: Path,
    chave: str,
    nome: str,
    cidade: str,
    valor: float,
    identificador: str,
) -> str:
    try:
        import qrcode
    except ModuleNotFoundError as error:
        raise RuntimeError(
            "Instale a biblioteca de QR Code com: "
            "pip install qrcode[pil]"
        ) from error

    payload = criar_payload_pix(
        chave=chave,
        nome=nome,
        cidade=cidade,
        valor=valor,
        identificador=identificador,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    image = qrcode.make(payload)
    image.save(output_path)
    return payload

