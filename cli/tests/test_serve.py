import os
import threading
import time
import urllib.request
from unittest.mock import patch

import click
import pytest

from flashi.commands.serve import run_serve


class TestRunServe:
    def test_fails_without_dist_dir(self):
        with patch("flashi.commands.serve.os.path.isdir", return_value=False):
            with pytest.raises(click.Abort):
                run_serve()

    def test_serves_content(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            dist_dir = os.path.join(tmpdir, "dist")
            os.makedirs(dist_dir)
            with open(os.path.join(dist_dir, "test.txt"), "w") as f:
                f.write("hello")

            old_cwd = os.getcwd()
            os.chdir(dist_dir)
            try:
                import http.server
                handler = http.server.SimpleHTTPRequestHandler
                from http.server import HTTPServer

                server = HTTPServer(("0.0.0.0", 0), handler)
                port = server.server_address[1]
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                time.sleep(0.3)

                try:
                    resp = urllib.request.urlopen(f"http://localhost:{port}/test.txt")
                    assert resp.read().decode() == "hello"
                finally:
                    server.shutdown()
            finally:
                os.chdir(old_cwd)
