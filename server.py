#!/usr/bin/env python3
import http.server
import urllib.parse
import random
import math
import os

# Simple debugging flag - set to True to enable debug prints
DEBUG = True

def debug_print(message):
    if DEBUG:
        print(f"[DEBUG] {message}")

class MinimalWebHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return
    
    def do_GET(self):
        self.handle_request()
    
    def do_POST(self):
        self.handle_request()
        
    def handle_request(self):
        # Parse URL and get POST data if any
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        post_params = {}
        
        debug_print(f"Request {self.command} {path}")
        
        if self.command == 'POST':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8')
            post_params = urllib.parse.parse_qs(post_data)
            debug_print(f"POST data: {post_params}")
        
        # Simple hardcoded credentials
        valid_users = {"admin": "password", "user": "123456"}
        
        # Check for existing login cookie
        logged_in_user = None
        if 'Cookie' in self.headers:
            cookies = self.headers['Cookie']
            debug_print(f"Cookies: {cookies}")
            for cookie in cookies.split(';'):
                cookie = cookie.strip()
                if cookie.startswith('user='):
                    username = cookie.split('=')[1]
                    if username in valid_users:
                        logged_in_user = username
                        debug_print(f"Found logged in user: {username}")
        
        # Handle logout
        if post_params.get('action', [''])[0] == 'logout':
            self.send_response(302)
            self.send_header('Location', '/')
            self.send_header('Set-Cookie', 'user=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/')
            self.end_headers()
            return
        
        # Handle login attempt
        if post_params.get('action', [''])[0] == 'login':
            username = post_params.get('username', [''])[0]
            password = post_params.get('password', [''])[0]
            debug_print(f"Login attempt: {username} / {password}")
            
            if username in valid_users and valid_users[username] == password:
                debug_print(f"Login successful for {username}")
                self.send_response(302)
                self.send_header('Location', path)
                self.send_header('Set-Cookie', f'user={username}; path=/')
                self.end_headers()
                return
            else:
                # Show login form with error
                error_html = "<p style='color:red'>Invalid username or password</p>"
                login_form = f"""<!DOCTYPE html>
<html>
<head><title>Login</title></head>
<body>
<h1>Login Required</h1>
{error_html}
<form method="post" action="{path}">
<p>Username: <input type="text" name="username" required></p>
<p>Password: <input type="password" name="password" required></p>
<p><input type="submit" value="Login"></p>
<input type="hidden" name="action" value="login">
</form>
<p><small>Try: admin/password or user/123456</small></p>
</body>
</html>"""
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(login_form.encode('utf-8'))
                return
        
        # If not logged in, show login form
        if not logged_in_user:
            login_form = f"""<!DOCTYPE html>
<html>
<head><title>Login</title></head>
<body>
<h1>Login Required</h1>
<form method="post" action="{path}">
<p>Username: <input type="text" name="username" required></p>
<p>Password: <input type="`" name="password" required></p>
<p><input type="submit" value="Login"></p>
<input type="hidden" name="action" value="login">
</form>
<p><small>Try: admin/password or user/123456</small></p>
</body>
</html>"""
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(login_form.encode('utf-8'))
            return
        
        # User is logged in - handle routes
        if path == "/" or path == "":
            # Home page with random number
            random_num = random.randint(1, 1000)
            home_html = f"""<!DOCTYPE html>
<html>
<head><title>Home</title></head>
<body>
<h1>Random number: {random_num}</h1>
<p><a href="/math">Math Page</a></p>
<form method="post" action="/">
<input type="hidden" name="action" value="logout">
<input type="submit" value="Logout">
</form>
</body>
</html>"""
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(home_html.encode('utf-8'))
            
        elif path == "/math":
            # Math page with perfect square checker
            result_html = ""
            
            # Handle perfect square check
            if post_params.get('action', [''])[0] == 'check_square':
                try:
                    number = int(post_params.get('number', ['0'])[0])
                    if number < 0:
                        is_square = False
                    else:
                        root = int(math.sqrt(number))
                        is_square = root * root == number
                    
                    if is_square:
                        root = int(math.sqrt(number))
                        result_html = f"<p><strong>{number} is a perfect square ({root} × {root} = {number})</strong></p>"
                    else:
                        result_html = f"<p><strong>{number} is NOT a perfect square</strong></p>"
                except ValueError:
                    result_html = "<p><strong>Please enter a valid integer</strong></p>"
            
            math_html = f"""<!DOCTYPE html>
<html>
<head><title>Math</title></head>
<body>
<h1>Perfect Square Checker</h1>
<form method="post" action="/math">
<p>Enter a number: <input type="number" name="number" required></p>
<p><input type="submit" value="Check"></p>
<input type="hidden" name="action" value="check_square">
</form>
{result_html}
<p><a href="/">Home</a></p>
<form method="post" action="/math">
<input type="hidden" name="action" value="logout">
<input type="submit" value="Logout">
</form>
</body>
</html>"""
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(math_html.encode('utf-8'))
            
        else:
            # 404
            self.send_response(404)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"<html><body><h1>404 Not Found Stupid</h1></body></html>")

def run_server(port=5000):
    server_address = ('0.0.0.0', port)
    httpd = http.server.HTTPServer(server_address, MinimalWebHandler)
    print(f"Server running on http://0.0.0.0:{port}")
    print("Test users: admin/password or user/123456")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")
        httpd.server_close()

if __name__ == '__main__':
    port = int(os.getenv('PORT', '5000'))
    run_server(port)