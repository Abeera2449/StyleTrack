"""Local HTTP server. No Flask, JavaScript, or external packages required."""
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit
from pathlib import Path
import webbrowser
from backend import PRODUCTS
from storage import load_records, save_records, load_target, save_target
from gui import render_dashboard

ROOT = Path(__file__).resolve().parent

class DashboardHandler(BaseHTTPRequestHandler):
    def send_content(self, content, content_type='text/html; charset=utf-8', status=200):
        if isinstance(content, str):
            content = content.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def dashboard(self, error='', status=200):
        self.send_content(render_dashboard(load_records(), load_target(), error), status=status)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/':
            self.dashboard()
        elif path == '/static/style.css':
            self.send_content((ROOT / 'static' / 'style.css').read_bytes(), 'text/css; charset=utf-8')
        elif path in {
            '/static/images/tshirt.jpg', '/static/images/hoodie.jpg',
            '/static/images/jacket.jpg', '/static/images/jeans.jpg'
        }:
            image = ROOT / path.lstrip('/')
            if image.is_file():
                self.send_content(image.read_bytes(), 'image/jpeg')
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def do_POST(self):
        if urlsplit(self.path).path != '/':
            self.send_error(404)
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 8192:
                raise ValueError('Invalid form size.')
            form = parse_qs(self.rfile.read(size).decode('utf-8'))
            def field(name):
                return form.get(name, [''])[0]
            records = load_records()
            action = field('action')
            if action == 'add':
                product = field('product')
                quantity = int(field('quantity'))
                day = date.fromisoformat(field('date'))
                if product not in PRODUCTS or not 0 < quantity <= 1000000:
                    raise ValueError('Select a product and a positive quantity up to 1,000,000.')
                cost, price = PRODUCTS[product]
                records.append({'date': day.isoformat(), 'product': product, 'quantity': quantity, 'cost': cost, 'price': price})
                save_records(records)
            elif action == 'target':
                target = int(field('target'))
                if not 0 < target <= 1000000000000:
                    raise ValueError('Enter a positive target up to 1 trillion.')
                save_target(target)
            elif action == 'delete':
                index = int(field('record'))
                if not 0 <= index < len(records):
                    raise ValueError('Record not found.')
                records.pop(index)
                save_records(records)
            else:
                raise ValueError('Invalid action.')
        except (ValueError, KeyError) as exc:
            self.dashboard(str(exc), 400)
            return
        self.send_response(303)
        self.send_header('Location', '/')
        self.send_header('Content-Length', '0')
        self.end_headers()

def main():
    # Fall back to a free port if 8000 is already occupied.
    try:
        server = HTTPServer(('127.0.0.1', 8000), DashboardHandler)
    except OSError:
        server = HTTPServer(('127.0.0.1', 0), DashboardHandler)
    url = f'http://127.0.0.1:{server.server_port}/'
    print(f'StyleTrack is running at {url}', flush=True)
    print('Keep this terminal open. Press Ctrl+C to stop.', flush=True)
    try:
        webbrowser.open(url)
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == '__main__':
    main()
