#!/usr/bin/env python3
"""
Minimal educational web application with cookie authentication
Using only Python standard library - no frameworks
"""

import http.server
import http.cookies
import urllib.parse
import random
import math
import hashlib
import os
from typing import Dict, Tuple, Optional

# Simple user database (username: password_hash)
USERS = {
    "admin": hashlib.sha256("password".encode()).hexdigest(),
    "user": hashlib.sha256("123456".encode()).hexdigest()
}

# Active sessions (session_id: username)
SESSIONS: Dict[str, str] = {}

class MinimalWebHandler(http.server.BaseHTTPRequestHandler):
    """Single handler for all HTTP requests - GET and POST"""
    
    def log_message(self, format, *args):
        """Override to reduce console spam"""
        return
    
    def get_session_id(self) -> Optional[str]:
        """Extract session ID from cookies"""
        if 'Cookie' not in self.headers:
            return None
        
        cookie = http.cookies.SimpleCookie(self.headers['Cookie'])
        session_cookie = cookie.get('session_id')
        return session_cookie.value if session_cookie else None
    
    def get_current_user(self) -> Optional[str]:
        """Get currently logged in username"""
        session_id = self.get_session_id()
        return SESSIONS.get(session_id) if session_id else None
    
    def create_session(self, username: str) -> str:
        """Create new session and return session ID"""
        session_id = hashlib.sha256(f"{username}{random.random()}".encode()).hexdigest()[:16]
        SESSIONS[session_id] = username
        return session_id
    
    def destroy_session(self):
        """Remove current session"""
        session_id = self.get_session_id()
        if session_id and session_id in SESSIONS:
            del SESSIONS[session_id]
    
    def send_html_response(self, html_content: str, set_cookie: str = None):
        """Send HTML response with optional cookie"""
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        if set_cookie:
            self.send_header('Set-Cookie', set_cookie)
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))
    
    def send_redirect(self, location: str, set_cookie: str = None):
        """Send redirect response with optional cookie"""
        self.send_response(302)
        self.send_header('Location', location)
        if set_cookie:
            self.send_header('Set-Cookie', set_cookie)
        self.end_headers()
    
    def render_login_form(self, path: str, error: str = "") -> str:
        """Render login form HTML"""
        error_html = f"<p style='color:red'>{error}</p>" if error else ""
        return f"""<!DOCTYPE html>
<html>
<head><title>Login Required</title></head>
<body>
<h1>Login Required</h1>
{error_html}
<form method="post" action="{path}">
<p>Username: <input type="text" name="username" required></p>
<p>Password: <input type="password" name="password" required></p>
<p><input type="submit" value="Login"></p>
<input type="hidden" name="action" value="login">
</form>
<p><small>Hint: admin/password or user/123456</small></p>
</body>
</html>"""
    
    def render_home_page(self, username: str) -> str:
        """Render home page with random number"""
        random_num = random.randint(1, 1000)
        return f"""<!DOCTYPE html>
<html>
<head><title>Home</title></head>
<body>
<p>Welcome, {username}!</p>
<h1>Random number: {random_num}</h1>
<p><a href="/math">Go to Math Page</a></p>
<form method="post" action="/" style="display:inline">
<input type="hidden" name="action" value="logout">
<input type="submit" value="Logout">
</form>
</body>
</html>"""
    
    def render_math_page(self, username: str, result: str = "") -> str:
        """Render math page with perfect square checker"""
        result_html = f"<p><strong>{result}</strong></p>" if result else ""
        return f"""<!DOCTYPE html>
<html>
<head><title>Math Page</title></head>
<body>
<p>Welcome, {username}!</p>
<h1>Perfect Square Checker</h1>
<form method="post" action="/math">
<p>Enter a number: <input type="number" name="number" required></p>
<p><input type="submit" value="Check"></p>
<input type="hidden" name="action" value="check_square">
</form>
{result_html}
<p><a href="/">Back to Home</a></p>
<form method="post" action="/math" style="display:inline">
<input type="hidden" name="action" value="logout">
<input type="submit" value="Logout">
</form>
</body>
</html>"""
    
    def is_perfect_square(self, n: int) -> bool:
        """Check if number is a perfect square"""
        if n < 0:
            return False
        root = int(math.sqrt(n))
        return root * root == n
    
    def handle_login(self, username: str, password: str) -> Tuple[bool, str]:
        """Handle login attempt"""
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        if username in USERS and USERS[username] == password_hash:
            return True, self.create_session(username)
        return False, ""
    
    def do_GET(self):
        """Handle all GET requests"""
        # Parse URL
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        
        # Get current user
        current_user = self.get_current_user()
        
        # If not logged in, show login form
        if not current_user:
            html = self.render_login_form(path)
            self.send_html_response(html)
            return
        
        # Handle authenticated routes
        if path == "/" or path == "":
            html = self.render_home_page(current_user)
            self.send_html_response(html)
        elif path == "/math":
            html = self.render_math_page(current_user)
            self.send_html_response(html)
        else:
            # 404 for unknown paths
            self.send_response(404)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"<html><body><h1>404 Not Found</h1></body></html>")
    
    def do_POST(self):
        """Handle all POST requests"""
        # Parse URL
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        
        # Get POST data
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        post_params = urllib.parse.parse_qs(post_data)
        
        # Get action
        action = post_params.get('action', [''])[0]
        
        # Handle logout
        if action == 'logout':
            self.destroy_session()
            cookie = "session_id=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/"
            self.send_redirect("/", cookie)
            return
        
        # Handle login
        if action == 'login':
            username = post_params.get('username', [''])[0]
            password = post_params.get('password', [''])[0]
            
            success, session_id = self.handle_login(username, password)
            if success:
                cookie = f"session_id={session_id}; path=/"
                self.send_redirect(path, cookie)
            else:
                html = self.render_login_form(path, "Invalid username or password")
                self.send_html_response(html)
            return
        
        # For other actions, user must be logged in
        current_user = self.get_current_user()
        if not current_user:
            html = self.render_login_form(path)
            self.send_html_response(html)
            return
        
        # Handle perfect square check
        if action == 'check_square' and path == '/math':
            try:
                number = int(post_params.get('number', ['0'])[0])
                is_square = self.is_perfect_square(number)
                result = f"{number} is {'a perfect square' if is_square else 'NOT a perfect square'}"
                if is_square:
                    root = int(math.sqrt(number))
                    result += f" ({root} × {root} = {number})"
                html = self.render_math_page(current_user, result)
                self.send_html_response(html)
            except ValueError:
                html = self.render_math_page(current_user, "Please enter a valid integer")
                self.send_html_response(html)
        else:
            # Redirect to GET for unknown POST actions
            self.send_redirect(path)

def run_server(port: int = 5000):
    """Start the HTTP server"""
    server_address = ('0.0.0.0', port)
    httpd = http.server.HTTPServer(server_address, MinimalWebHandler)
    print(f"Server running on http://0.0.0.0:{port}")
    print("Available users:")
    print("- admin / password")
    print("- user / 123456")
    print("\nPress Ctrl+C to stop the server")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")
        httpd.server_close()

if __name__ == '__main__':
    # Get port from environment or use default
    port = int(os.getenv('PORT', '5000'))
    run_server(port)
