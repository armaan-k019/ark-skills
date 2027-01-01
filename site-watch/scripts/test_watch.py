"""Runs watch.sh against a server on this machine. python3 test_watch.py"""
import http.server
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

WATCH = Path(__file__).with_name("watch.sh")


class Site(http.server.BaseHTTPRequestHandler):
    code = 200

    def do_GET(self):
        self.send_response(Site.code)
        self.end_headers()
        self.wfile.write(b"<h1>Tide station</h1>")

    def log_message(self, *args):
        pass


class WatchTest(unittest.TestCase):
    def setUp(self):
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.dir = tempfile.TemporaryDirectory()
        Site.code = 200

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.dir.cleanup()

    def look(self, text="Tide station", state=None):
        base = f"http://127.0.0.1:{self.server.server_port}"
        r = subprocess.run([WATCH, state or f"{self.dir.name}/state", base, f"/=200:{text}"], capture_output=True, text=True)
        return r.returncode, r.stdout

    def test_says_down_once_on_the_second_failure_and_up_once(self):
        self.assertEqual(self.look(), (0, ""))
        Site.code = 500
        self.assertEqual(self.look(), (0, ""))
        code, out = self.look()
        self.assertEqual(code, 1)
        self.assertIn("DOWN", out)
        self.assertIn("expected 200", out)
        self.assertEqual(self.look(), (0, ""))
        Site.code = 200
        self.assertEqual(self.look()[1].split()[0], "UP")
        self.assertEqual(self.look(), (0, ""))

    def test_one_blip_says_nothing(self):
        Site.code = 500
        self.look()
        Site.code = 200
        self.assertEqual(self.look(), (0, ""))
        Site.code = 500
        self.assertEqual(self.look(), (0, ""))

    def test_a_200_with_the_wrong_page_counts_as_down(self):
        self.look("Not there")
        self.assertEqual(self.look("Not there")[0], 1)

    def test_a_state_file_it_cannot_write_is_an_error(self):
        self.assertEqual(self.look(state="/nonexistent/state")[0], 2)


if __name__ == "__main__":
    unittest.main()
