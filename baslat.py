"""Hesap makinesi web sunucusu - 8080 portu."""
from __future__ import annotations

import http.server
import json
import os
import socketserver
import sys
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

PORT = 8080
DIRECTORY = os.path.dirname(os.path.abspath(__file__))

REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/rss+xml, application/xml, text/xml, */*",
}


class ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def log_message(self, format, *args):  # noqa: A002
        sys.stderr.write("%s - - [%s] %s\n" % (
            self.client_address[0], self.log_date_time_string(), format % args))

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/haberler":
            try:
                haberler = fetch_haberler()
                body = json.dumps({"haberler": haberler}, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(body)
            except Exception as err:
                body = json.dumps({"error": str(err)}, ensure_ascii=False).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            return
        super().do_GET()


def fetch_haberler():
    urls = [
        "https://www.trthaber.com/ekonomi_articles.rss",
        "https://www.aa.com.tr/tr/rss/default?cat=ekonomi",
    ]
    for url in urls:
        try:
            req = urllib.request.Request(url, headers=REQUEST_HEADERS)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = resp.read()
            root = ET.fromstring(data)
            items = []
            for item in root.findall(".//item")[:2]:
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                pub_date = (item.findtext("pubDate") or "").strip()
                if title and link:
                    items.append({
                        "title": title,
                        "link": link,
                        "pubDate": pub_date,
                    })
            if items:
                return items
        except Exception:
            continue
    return []


def main():
    with ReusableThreadingTCPServer(("", PORT), Handler) as httpd:
        print("=" * 50)
        print("Web Hesap Makinesi Sunucusu")
        print("=" * 50)
        print(f"Adres: http://localhost:{PORT}")
        print("=" * 50)
        print("Tablet / ayni agdaki cihazlardan icin:")
        print("  http://<bu-bilgisayarin-ip-adresi>:8080")
        print("IP adresi icin: hostname -I (Linux) / ipconfig (Windows)")
        print("=" * 50)
        print("Durdurmak icin: Ctrl+C")
        print()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nSunucu durduruldu.")


if __name__ == "__main__":
    main()
