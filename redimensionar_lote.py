"""
Redimensionar e exportar artes em lote — Studio MD
----------------------------------------------------
Pega UMA arte (ex: flyer_final.png) e gera automaticamente várias
versões prontas para diferentes usos: feed, story, WhatsApp, impressão.

COMO USAR:
1. Instale o Pillow (só precisa fazer isso uma vez):
   pip install Pillow

2. Coloque a arte original numa pasta, por exemplo:
   /caminho/para/artes/flyer_cliente_x.png

3. Rode o script:
   python3 redimensionar_lote.py flyer_cliente_x.png

   Ou, para processar TODAS as imagens de uma pasta de uma vez:
   python3 redimensionar_lote.py --pasta ./artes

O resultado sai numa subpasta "exportado/" ao lado do arquivo original,
com um arquivo pra cada formato configurado abaixo.
"""

import sys
import argparse
from pathlib import Path
from PIL import Image, ImageOps

# ---------------------------------------------------------------
# CONFIGURE AQUI os formatos que você quer gerar.
# "fit" = a imagem inteira aparece, com fundo branco se sobrar espaço
# "fill" = a imagem preenche todo o quadro, cortando o que sobrar
# ---------------------------------------------------------------
FORMATOS = {
    "feed_instagram":   {"size": (1080, 1080), "modo": "fit"},
    "story_instagram":  {"size": (1080, 1920), "modo": "fill"},
    "whatsapp_status":  {"size": (1080, 1920), "modo": "fill"},
    "post_facebook":    {"size": (1200, 630),  "modo": "fit"},
    "impressao_A4_300dpi": {"size": (2480, 3508), "modo": "fit"},
}

COR_FUNDO = (255, 255, 255)  # branco — troque se sua marca usar outra cor de fundo


def processar_imagem(caminho_origem: Path, pasta_saida: Path) -> list[Path]:
    """Gera todos os formatos e devolve os arquivos criados."""
    caminho_origem = Path(caminho_origem)
    pasta_saida = Path(pasta_saida)
    with Image.open(caminho_origem) as original:
        imagem = original.convert("RGB")
    pasta_saida.mkdir(parents=True, exist_ok=True)
    arquivos_criados = []

    for nome_formato, config in FORMATOS.items():
        tamanho = config["size"]
        modo = config["modo"]

        if modo == "fit":
            resultado = ImageOps.pad(imagem, tamanho, color=COR_FUNDO, method=Image.LANCZOS)
        else:  # fill
            resultado = ImageOps.fit(imagem, tamanho, method=Image.LANCZOS)

        nome_arquivo = f"{caminho_origem.stem}_{nome_formato}.jpg"
        destino = pasta_saida / nome_arquivo
        resultado.save(destino, quality=92, optimize=True)
        arquivos_criados.append(destino)
        print(f"  [OK] {nome_arquivo}  ({tamanho[0]}x{tamanho[1]})")

    return arquivos_criados


def redimensionar(
    origem: Path,
    pasta_saida: Path | None = None,
) -> list[Path]:
    """API usada pela interface do StudioMD Manager."""
    origem = Path(origem)
    if not origem.is_file():
        raise FileNotFoundError(f"Imagem não encontrada: {origem}")
    return processar_imagem(
        origem,
        Path(pasta_saida) if pasta_saida else origem.parent / "exportado",
    )


def main():
    parser = argparse.ArgumentParser(description="Redimensiona artes em lote para vários formatos.")
    parser.add_argument("arquivo", nargs="?", help="Caminho de uma imagem única")
    parser.add_argument("--pasta", help="Processa todas as imagens (.png/.jpg) de uma pasta")
    args = parser.parse_args()

    if not args.arquivo and not args.pasta:
        print("Uso: python3 redimensionar_lote.py minha_arte.png")
        print("  ou: python3 redimensionar_lote.py --pasta ./artes")
        sys.exit(1)

    arquivos = []
    if args.pasta:
        pasta = Path(args.pasta)
        arquivos = list(pasta.glob("*.png")) + list(pasta.glob("*.jpg")) + list(pasta.glob("*.jpeg"))
        if not arquivos:
            print(f"Nenhuma imagem encontrada em {pasta}")
            sys.exit(1)
    else:
        arquivos = [Path(args.arquivo)]

    for arquivo in arquivos:
        if not arquivo.exists():
            print(f"⚠ Arquivo não encontrado: {arquivo}")
            continue
        print(f"Processando {arquivo.name}...")
        pasta_saida = arquivo.parent / "exportado"
        processar_imagem(arquivo, pasta_saida)

    print("\nPronto! Confira a pasta 'exportado/'.")


if __name__ == "__main__":
    main()
