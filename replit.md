# Overview

This is a minimal educational web application built using only Python's standard library without any external frameworks. The application demonstrates the absolute simplest possible web server implementation with cookie-based authentication. It serves as a learning tool for understanding fundamental web development concepts including HTTP request handling, user authentication, and cookie-based state persistence. The entire application logic is contained within a single method to maintain maximum simplicity.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Web Server Architecture
- **Single-file application**: All functionality contained in `server.py` for maximum simplicity
- **Standard library only**: Uses Python's built-in `http.server` module to avoid external dependencies
- **Single method pattern**: All HTTP request handling (GET and POST) managed by one `handle_request()` method

## Authentication System
- **Plain text password storage**: User credentials stored as simple key-value pairs in dictionary for educational simplicity
- **Cookie-based authentication**: User login state maintained through simple browser cookies containing username
- **No server-side sessions**: Authentication state stored entirely in browser cookies to eliminate server-side complexity
- **Hardcoded credentials**: Two test users (admin/password, user/123456) defined directly in code

## Data Storage
- **No persistent storage**: All data is temporary and resets when server restarts
- **Cookie-only state**: No server-side session storage or databases
- **Hardcoded users**: Default users defined directly in code for educational purposes

## Security Considerations
- **Educational-level security**: Plain text passwords and simple cookie authentication for learning purposes only
- **Minimal implementation**: Prioritizes code simplicity over security features
- **No production security**: Not suitable for real-world applications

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