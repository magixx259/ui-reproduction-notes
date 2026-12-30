"""Serve the optional, single-use KYROX check panel on loopback."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
import argparse
import json
import asyncio
import catalogue


class Demo(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()

    def local(self):
        return self.headers.get("Host") == self.server.host

    def do_GET(self):
        assets = {"/": ("panel.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                  "/app.css": ("app.css", "text/css")}
        if self.path not in assets or not self.local():
            return self.send_error(404)
        name, kind = assets[self.path]
        data = Path(__file__).with_name(name).read_bytes()
        self.reply(kind)
        self.wfile.write(data)

    def do_POST(self):
        if not (self.path == "/run" and self.local() and self.headers.get("X-Check") == "catalogue"
                and self.headers.get("Origin") == "http://" + self.server.host):
            return self.send_error(403)
        if self.server.started:
            return self.send_error(409)
        self.server.started = True
        self.reply("application/x-ndjson")

        def emit(event):
            line = json.dumps(event, allow_nan=False)
            print(line, flush=True)
            self.wfile.write(line.encode() + b"\n")
            self.wfile.flush()

        try:
            self.server.status = asyncio.run(catalogue.run(self.server.directory, emit, pace=1.45))
        except OSError:
            self.server.status = 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Local KYROX checkout")
    location = parser.parse_args().folder.resolve()
    if not (location / "server.py").is_file():
        parser.error("Missing KYROX server.py")
    with HTTPServer(("127.0.0.1", 0), Demo) as httpd:
        httpd.directory = location
        httpd.host = f"127.0.0.1:{httpd.server_port}"
        httpd.started = False
        httpd.status = 2
        print(f"http://{httpd.host}/", flush=True)
        while not httpd.started:
            httpd.handle_request()
    raise SystemExit(httpd.status)
