# Overview

This is a minimal educational web application built using only Python's standard library without any external frameworks. The application demonstrates basic web server functionality with cookie-based session authentication. It serves as a learning tool for understanding fundamental web development concepts including HTTP request handling, user authentication, session management, and cookie-based state persistence.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Web Server Architecture
- **Single-file application**: All functionality contained in `server.py` for simplicity
- **Standard library only**: Uses Python's built-in `http.server` module to avoid external dependencies
- **Single handler pattern**: `MinimalWebHandler` class extends `BaseHTTPRequestHandler` to process all HTTP requests (GET and POST)

## Authentication System
- **Hash-based password storage**: User passwords stored as SHA256 hashes in a simple dictionary
- **Cookie-based sessions**: Authentication state maintained through browser cookies containing session IDs
- **In-memory session store**: Active sessions stored in a global dictionary mapping session IDs to usernames
- **Simple session creation**: Session IDs generated using SHA256 hash of username plus random value

## Data Storage
- **In-memory storage**: All user data and sessions stored in Python dictionaries
- **No persistence**: Data resets when server restarts (educational/demo purposes)
- **Hardcoded users**: Default users defined directly in code for simplicity

## Security Considerations
- **Password hashing**: Uses SHA256 for password storage (educational level security)
- **Session management**: Basic session invalidation and tracking
- **Minimal attack surface**: Simple implementation reduces complexity but lacks production security features

# External Dependencies

## Standard Library Modules
- `http.server` - Core web server functionality
- `http.cookies` - Cookie parsing and management
- `urllib.parse` - URL and form data parsing
- `hashlib` - Password hashing and session ID generation
- `random` - Session ID entropy
- `math` - Mathematical operations
- `os` - Operating system interface
- `typing` - Type hints for better code documentation

## No External Services
- No database connections
- No third-party APIs
- No external authentication providers
- No cloud services or external storage