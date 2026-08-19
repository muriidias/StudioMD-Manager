"""
Marca d'água automática em lote — Studio MD
----------------------------------------------
Aplica sua logo (ou um texto) como marca d'água em todas as imagens
de uma pasta — útil para mandar prévia pro cliente antes de liberar
o arquivo final sem marca.

COMO USAR:
1. Instale o Pillow (só uma vez):
   pip install Pillow

2a. Com uma LOGO (recomendado, fica mais profissional):
   python3 marca_dagua.py --pasta ./artes --logo minha_logo.png

2b. Ou só com TEXTO, se não tiver uma logo em PNG à mão:
   python3 marca_dagua.py --pasta ./artes --texto "STUDIO MD - PRÉVIA"

O resultado sai numa subpasta "com_marca_dagua/" dentro da pasta indicada.
Dica: use uma logo em PNG com fundo transparente — fica muito melhor.
"""

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OPACIDADE = 130       # 0 (invisível) a 255 (sólido) — ajuste ao gosto
MARGEM = 30            # distância da borda, em pixels
ESCALA_LOGO = 0.18     # a logo ocupa ~18% da largura da imagem


def aplicar_logo(imagem: Image.Image, logo_path: Path) -> Image.Image:
    imagem = imagem.convert("RGBA")
    with Image.open(logo_path) as logo_original:
        logo = logo_original.convert("RGBA")

    largura_logo = int(imagem.width * ESCALA_LOGO)
    proporcao = largura_logo / logo.width
    logo = logo.resize((largura_logo, int(logo.height * proporcao)), Image.LANCZOS)

    # ajusta a opacidade da logo
    r, g, b, alpha = logo.split()
    alpha = alpha.point(lambda p: int(p * (OPACIDADE / 255)))
    logo.putalpha(alpha)

    posicao = (imagem.width - logo.width - MARGEM, imagem.height - logo.height - MARGEM)
    camada = Image.new("RGBA", imagem.size, (0, 0, 0, 0))
    camada.paste(logo, posicao, logo)

    return Image.alpha_composite(imagem, camada).convert("RGB")


def aplicar_texto(imagem: Image.Image, texto: str) -> Image.Image:
    imagem = imagem.convert("RGBA")
    camada = Image.new("RGBA", imagem.size, (0, 0, 0, 0))
    desenho = ImageDraw.Draw(camada)

    tamanho_fonte = max(18, imagem.width // 25)
    try:
        fonte = ImageFont.truetype("DejaVuSans-Bold.ttf", tamanho_fonte)
    except OSError:
        fonte = ImageFont.load_default()

    caixa = desenho.textbbox((0, 0), texto, font=fonte)
    largura_texto = caixa[2] - caixa[0]
    altura_texto = caixa[3] - caixa[1]
    posicao = (imagem.width - largura_texto - MARGEM, imagem.height - altura_texto - MARGEM)

    desenho.text(posicao, texto, font=fonte, fill=(255, 255, 255, OPACIDADE))
    return Image.alpha_composite(imagem, camada).convert("RGB")


def processar_imagens(
    imagens: list[Path],
    pasta_saida: Path,
    logo: Path | None = None,
    texto: str | None = None,
) -> list[Path]:
    """Aplica a marca e devolve a lista de arquivos criados."""
    if logo is None and not (texto or "").strip():
        raise ValueError("Escolha uma logo ou informe o texto da marca d'água.")
    if logo is not None and not Path(logo).is_file():
        raise FileNotFoundError(f"Logo não encontrada: {logo}")

    pasta_saida = Path(pasta_saida)
    pasta_saida.mkdir(parents=True, exist_ok=True)
    criados = []
    for caminho in imagens:
        caminho = Path(caminho)
        with Image.open(caminho) as imagem:
            if logo is not None:
                resultado = aplicar_logo(imagem, Path(logo))
            else:
                resultado = aplicar_texto(imagem, texto or "")
        destino = pasta_saida / caminho.name
        resultado.save(destino, quality=92, optimize=True)
        criados.append(destino)
    return criados


def main():
    parser = argparse.ArgumentParser(description="Aplica marca d'água em lote.")
    parser.add_argument("--pasta", required=True, help="Pasta com as imagens a marcar")
    parser.add_argument("--logo", help="Caminho para o arquivo de logo (PNG)")
    parser.add_argument("--texto", help="Texto a usar como marca d'água (se não tiver logo)")
    args = parser.parse_args()

    if not args.logo and not args.texto:
        print("Informe --logo caminho_da_logo.png OU --texto \"seu texto\"")
        return

    pasta = Path(args.pasta)
    imagens = list(pasta.glob("*.png")) + list(pasta.glob("*.jpg")) + list(pasta.glob("*.jpeg"))
    if not imagens:
        print(f"Nenhuma imagem encontrada em {pasta}")
        return

    pasta_saida = pasta / "com_marca_dagua"
    pasta_saida.mkdir(exist_ok=True)

    for caminho in imagens:
        imagem = Image.open(caminho)
        if args.logo:
            resultado = aplicar_logo(imagem, Path(args.logo))
        else:
            resultado = aplicar_texto(imagem, args.texto)

        destino = pasta_saida / caminho.name
        resultado.save(destino, quality=92)
        print(f"  [OK] {caminho.name}")

    print(f"\nPronto! {len(imagens)} imagem(ns) salvas em '{pasta_saida}'.")


if __name__ == "__main__":
    main()
