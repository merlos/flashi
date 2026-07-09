import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

from flashi.core.console import fatal, info
from flashi.core.logger import log


def run_serve():
    project_dir = os.getcwd()
    dist_dir = os.path.join(project_dir, "dist")
    log(f"Project directory: {project_dir}")
    log(f"Dist directory: {dist_dir}")

    if not os.path.isdir(dist_dir):
        fatal(f"Error: dist/ directory not found in {project_dir}")

    os.chdir(dist_dir)
    log(f"Changed working directory to: {dist_dir}")

    handler = SimpleHTTPRequestHandler
    server = HTTPServer(("0.0.0.0", 8000), handler)
    log(f"Server started on port 8000")
    info("Serving flashi content at http://0.0.0.0:8000")
    info("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log("Server stopped via KeyboardInterrupt")
        server.shutdown()
