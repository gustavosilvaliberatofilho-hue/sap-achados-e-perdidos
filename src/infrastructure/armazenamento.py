import base64
from io import BytesIO

from PIL import Image, UnidentifiedImageError

from src.domain.registro_objeto import FotoInvalida


TIPO_MIME_FOTO = "image/jpeg"
PREFIXO_DATA_URI = f"data:{TIPO_MIME_FOTO};base64,"


def converter_para_data_uri(imagem: Image.Image) -> str:
    # RN04 - ver docs/01-escopo-e-regras.md
    dados = BytesIO()
    imagem.convert("RGB").save(dados, format="JPEG", quality=85)
    return PREFIXO_DATA_URI + base64.b64encode(dados.getvalue()).decode("ascii")


def salvar_foto(arquivo) -> str:
    # RN04 - ver docs/01-escopo-e-regras.md
    try:
        with Image.open(arquivo) as imagem:
            imagem.verify()
        arquivo.seek(0)
        with Image.open(arquivo) as imagem:
            return converter_para_data_uri(imagem)
    except (UnidentifiedImageError, OSError, ValueError) as erro:
        raise FotoInvalida() from erro
