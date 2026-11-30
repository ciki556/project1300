#!/usr/bin/env python3
"""Tiny local web server for Project 1300.

    python serve.py          ->  http://localhost:1300

Only the Python standard library is used. File types are set explicitly, because on some
Windows machines Python otherwise serves .js files as text/plain and the browser refuses them.
"""
import http.server, os, socketserver, sys, webbrowser

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 1300
os.chdir(os.path.dirname(os.path.abspath(__file__)))


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        '.js': 'text/javascript', '.mjs': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json',
        '.css': 'text/css', '.svg': 'image/svg+xml', '.html': 'text/html', '': 'application/octet-stream',
    }

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == '__main__':
    try:
        httpd = Server(('127.0.0.1', PORT), Handler)
    except OSError:
        print(f'Port {PORT} is busy. Try:  python serve.py {PORT + 1}')
        sys.exit(1)
    url = f'http://localhost:{PORT}'
    print(f'Project 1300 is running at {url}   (Ctrl+C to stop)')
    if '--no-browser' not in sys.argv:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('\nStopped.')
