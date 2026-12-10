"""Local HTTP stub checks provider smoke contract (no cloud credentials needed)."""
from __future__ import annotations
import json
from io import BytesIO
from zipfile import ZipFile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from deploy.provider_smoke import check, PROVIDERS


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        return

    def do_GET(self):
        if self.path in ('/health', '/lecture-workspace'):
            payload = b'{"status":"healthy"}' if self.path == '/health' else b'<html>Workspace</html>'
            self.send_response(200)
            self.end_headers()
            self.wfile.write(payload)
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get('Content-Length', '0'))
        _ = self.rfile.read(length)
        if self.path == '/api/lecture/outline':
            payload = json.dumps({'title':'Demo','skill_level':'advanced',
                                  'sources':[{'source_id':'S1','filename':'sample.pdf'}],
                                  'outline':[{'title':'A','points':['Evidence.'],
                                              'source_ids':['S1'],'source_pages':{'S1':[1]}}]}).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.end_headers()
            self.wfile.write(payload)
        elif self.path == '/api/lecture/export':
            self.send_response(200)
            self.send_header('Content-Type','application/vnd.openxmlformats-officedocument.presentationml.presentation')
            self.end_headers()
            buffer = BytesIO()
            with ZipFile(buffer, 'w') as archive:
                archive.writestr('[Content_Types].xml', '<Types/>')
                archive.writestr('ppt/presentation.xml', '<presentation/>')
                archive.writestr('ppt/slides/slide1.xml', '<slide/>')
                archive.writestr('ppt/slides/slide2.xml', '<slide/>')
            self.wfile.write(buffer.getvalue())
        else:
            self.send_error(404)


def test_health_on_all_four_provider_labels():
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f'http://127.0.0.1:{server.server_port}'
        for provider in PROVIDERS:
            report = check(provider, url)
            assert report['success'], report
            assert report['checks']['/health']['status'] == 200
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def test_full_smoke_contract_with_local_fake_server(tmp_path):
    pdf = tmp_path/'sample.pdf'
    pdf.write_bytes(b'%PDF-1.5\n%Fake PDF for HTTP test')
    server = ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        report = check('multipass', f'http://127.0.0.1:{server.server_port}',
                       full=True, pdfs=[pdf], count=2)
        assert report['success'], report
        assert report['checks']['export']['ok']
        assert report['checks']['outline']['slides'] == 2
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
