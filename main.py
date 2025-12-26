import re
from http.server import SimpleHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json
from http import HTTPStatus

class MyHendler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parse = urlparse(self.path)
        if parse.path.startswith('/media/'):
            return super().do_GET()
        paths = [
            (r'^/$', self.index),
            (r'^/blog/(\d+)$', self.blog)
        ]
        for path, view in paths:
            if re.match(path, parse.path):
                return view()
        return self.err_404()
    
    def err_404(self):
        self.send_error(HTTPStatus.NOT_FOUND, "File not found")
    
    def index(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        parse = urlparse(self.path)
        with open('media/main.html','r', encoding='utf-8') as f:
            html = f.read()
        buttons = self.generate_buttons() 
        html = html.replace('</form>', f'</form>{buttons}')
        self.wfile.write(html.encode('utf-8'))


    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode('utf-8')
        qs = parse_qs(post_data)
        with open("media/blog.json", "r", encoding="utf-8") as file:
            json_data = json.load(file)
        new_id = str(len(json_data) + 1)
        json_data[new_id] = {
            "name": qs["name"][0], 
            "author": qs["author"][0],
            "text": qs["text"][0],
        }
        with open("media/blog.json", "w", encoding="utf-8") as file:
            json.dump(json_data, file, ensure_ascii=False, indent=4)

        self.send_response(302)
        self.send_header('Location', '/')
        self.end_headers()

    def blog(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        parse = urlparse(self.path).path
        match = re.search(r'^/blog/(\d+)$', parse)
        id_blog = match.group(1)
        with open("media/blog.json", "r", encoding="utf-8") as file:
                json1= json.load(file)
        blog = json1[id_blog]
        with open('media/blog.html', 'r', encoding='utf-8') as f:
            html = f.read().format(name=blog["name"],author=blog["author"],text=blog["text"])
        self.wfile.write(html.encode('utf-8'))
    
    def generate_buttons(self):
        with open('media/blog.json', 'r', encoding='utf-8') as f:
            blogs = json.load(f)
            buttons = '<div>'
            for blog_id in blogs:
                buttons += f'<a href="/blog/{blog_id}"><button>{blog_id}</button></a>'
            buttons += '</div>'
            return buttons

def run(server_class=HTTPServer, handler_class=SimpleHTTPRequestHandler):
    httpd = server_class(('', 8000), handler_class)
    httpd.serve_forever()

if __name__ == "__main__":
    run(HTTPServer, MyHendler)
