#!/usr/bin/env python3
import http.server
import socketserver
import os

# Define the port to run the server on
# Changed from 8082 to 8083 due to port conflict
PORT = 8083

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

# Change to that directory
os.chdir(script_dir)

# Create handler for serving files
Handler = http.server.SimpleHTTPRequestHandler

# Create and start the server
with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"COVID-19 Dashboard server running at http://localhost:{PORT}/")
    print("Press Ctrl+C to stop the server")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")