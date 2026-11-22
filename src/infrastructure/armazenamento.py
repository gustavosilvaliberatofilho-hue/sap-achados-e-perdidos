from pathlib import Path
from uuid import uuid4

from django.conf import settings
from PIL import Image, UnidentifiedImageError

from src.domain.registro_objeto import FotoInvalida


def salvar_foto(arquivo) -> str:
    # RN04 - ver docs/01-escopo-e-regras.md
    try:
        with Image.open(arquivo) as imagem:
            imagem.verify()
        arquivo.seek(0)
        with Image.open(arquivo) as imagem:
            imagem = imagem.convert("RGB")
            diretorio = Path(settings.MEDIA_ROOT) / "objetos"
            diretorio.mkdir(parents=True, exist_ok=True)
            nome_arquivo = f"{uuid4().hex}.jpg"
            imagem.save(diretorio / nome_arquivo, format="JPEG", quality=85)
    except (UnidentifiedImageError, OSError, ValueError) as erro:
        raise FotoInvalida() from erro
    return f"{settings.MEDIA_URL.rstrip('/')}/objetos/{nome_arquivo}"
