"""Hesap makinesi web sunucusu (http.server)."""
from __future__ import annotations

import http.server
import socketserver
import os
import sys

PORT = 8000
DIRECTORY = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def log_message(self, format, *args):  # noqa: A002
        sys.stderr.write("%s - - [%s] %s\n" % (self.client_address[0], self.log_date_time_string(), format % args))


def main():
    os.chdir(DIRECTORY)
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print("=" * 50)
        print("Hesap Makinesi Web Sunucusu")
        print("=" * 50)
        print(f"Yerel erişim:   http://localhost:{PORT}")
        print(f"127.0.0.1:      http://127.0.0.1:{PORT}")
        print(f"Ağ erişim:      http://<bu-bilgisayarin-ip-adresi>:{PORT}")
        print("=" * 50)
        print("Tablet icin: Ayni Wi-Fi aginda olsun, tarayiciya yukaridaki")
        print("ag erisim adresini girin. IP adresini ogrenmek icin:")
        print("  Linux  : hostname -I   (veya: ip addr)")
        print("  Windows: ipconfig")
        print("=" * 50)
        print("Durdurmak icin: Ctrl+C")
        print()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nSunucu durduruldu.")


if __name__ == "__main__":
    main()
