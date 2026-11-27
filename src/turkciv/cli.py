"""Komut satırı: `turkciv build` (veriyi üret) ve `turkciv serve` (siteyi yerelde sun)."""

from __future__ import annotations

import argparse
import functools
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from turkciv.settings import Settings


def cmd_build(args: argparse.Namespace) -> int:
    from turkciv.pipeline.build import build

    build(Settings.load(), refresh=args.refresh)
    return 0


class _Handler(SimpleHTTPRequestHandler):
    # Windows kayıt defteri .js'yi text/plain eşleyebiliyor; ES modülleri doğru MIME tipi ister.
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".json": "application/json"}

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


def cmd_serve(args: argparse.Namespace) -> int:
    settings = Settings.load()
    port = args.port or settings.port
    handler = functools.partial(_Handler, directory=str(settings.root / "app"))
    with ThreadingHTTPServer((args.host, port), handler) as httpd:
        print(f"turkciv: http://{'localhost' if args.host in ('127.0.0.1', '0.0.0.0') else args.host}:{port}  (Ctrl+C ile durdur)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="turkciv", description="Türkiye strateji haritası veri hattı")
    sub = parser.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="kaynakları indirip app/data/*.json üret")
    b.add_argument("--refresh", action="store_true", help="önbelleği yok say, her şeyi yeniden indir")
    b.set_defaults(func=cmd_build)

    s = sub.add_parser("serve", help="app/ klasörünü yerel sunucuda aç")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=None)
    s.set_defaults(func=cmd_serve)

    args = parser.parse_args(argv)
    return args.func(args)
