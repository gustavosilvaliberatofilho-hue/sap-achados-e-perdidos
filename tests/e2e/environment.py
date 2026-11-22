import os
import shutil
import threading
from wsgiref.simple_server import make_server

import django
from django.core.management import call_command

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from asgiref.sync import sync_to_async  # noqa: E402
from django.contrib.staticfiles.handlers import StaticFilesHandler  # noqa: E402
from config.wsgi import application  # noqa: E402

os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")


def before_all(context):
    context.server = make_server("127.0.0.1", 8001, StaticFilesHandler(application))
    context.server_thread = threading.Thread(target=context.server.serve_forever)
    context.server_thread.daemon = True
    context.server_thread.start()
    context.base_url = "http://127.0.0.1:8001"
    from playwright.sync_api import sync_playwright

    context.playwright = sync_playwright().start()
    context.browser = context.playwright.chromium.launch(headless=True)


def before_scenario(context, scenario):
    call_command("flush", verbosity=0, interactive=False)
    call_command("migrate", verbosity=0, run_syncdb=True)
    context.page = context.browser.new_page()


def after_scenario(context, scenario):
    if hasattr(context, "page"):
        context.page.close()
    if hasattr(context, "diretorio_fotos"):
        shutil.rmtree(context.diretorio_fotos, ignore_errors=True)
    if hasattr(context, "arquivos_media"):
        for arquivo in context.arquivos_media:
            arquivo.unlink(missing_ok=True)


def after_all(context):
    if hasattr(context, "browser"):
        context.browser.close()
    if hasattr(context, "playwright"):
        context.playwright.stop()
    if hasattr(context, "server"):
        context.server.shutdown()
    if hasattr(context, "server_thread"):
        context.server_thread.join()
