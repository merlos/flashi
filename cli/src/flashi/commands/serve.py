import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

import click


def run_serve():
    project_dir = os.getcwd()
    dist_dir = os.path.join(project_dir, "dist")

    if not os.path.isdir(dist_dir):
        click.echo(f"Error: dist/ directory not found in {project_dir}", err=True)
        raise click.Abort()

    os.chdir(dist_dir)
    handler = SimpleHTTPRequestHandler
    server = HTTPServer(("0.0.0.0", 8000), handler)
    click.echo("Serving flashi content at http://0.0.0.0:8000")
    click.echo("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
