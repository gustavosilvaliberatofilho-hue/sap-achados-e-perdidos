import base64
from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from src.domain.registro_objeto import FotoInvalida
from src.infrastructure.armazenamento import (
    PREFIXO_DATA_URI,
    converter_para_data_uri,
    salvar_foto,
)


def imagem_upload(nome="foto.jpg", cor="black"):
    dados = BytesIO()
    Image.new("RGB", (8, 8), cor).save(dados, format="JPEG")
    return SimpleUploadedFile(nome, dados.getvalue(), content_type="image/jpeg")


def imagem_da_uri(uri):
    return Image.open(BytesIO(base64.b64decode(uri.split(",", 1)[1])))


def test_salvar_foto_retorna_jpeg_em_data_uri_sem_gravar_arquivo(settings, tmp_path):
    # RN04, RN19 - a foto volta embutida no valor e não depende de media/
    settings.MEDIA_ROOT = tmp_path / "media"

    uri = salvar_foto(imagem_upload())

    assert uri.startswith(PREFIXO_DATA_URI)
    with imagem_da_uri(uri) as imagem:
        assert imagem.format == "JPEG"
        assert imagem.mode == "RGB"
    assert not (settings.MEDIA_ROOT / "objetos").exists()


def test_salvar_foto_converte_imagem_para_rgb():
    # RN04 - a conversão para JPEG usa RGB, como no cadastro anterior
    uri = salvar_foto(imagem_upload(cor="blue"))

    with imagem_da_uri(uri) as imagem:
        assert imagem.mode == "RGB"


def test_salvar_foto_rejeita_arquivo_que_nao_e_imagem():
    # RN04 - arquivo inválido continua bloqueado
    arquivo = SimpleUploadedFile("falso.jpg", b"nao sou uma imagem", content_type="image/jpeg")

    with pytest.raises(FotoInvalida):
        salvar_foto(arquivo)


def test_converter_imagem_em_memoria_gera_data_uri():
    # RN04 - o seed usa a mesma conversão, sem passar por arquivo local
    uri = converter_para_data_uri(Image.new("RGB", (8, 8), "red"))

    assert uri.startswith(PREFIXO_DATA_URI)
    with imagem_da_uri(uri) as imagem:
        vermelho, verde, azul = imagem.getpixel((0, 0))
        assert (vermelho, verde, azul) == pytest.approx((255, 0, 0), abs=5)
