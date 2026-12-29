"""Tests for offline.sh. Nothing here needs, or can reach, the network."""
import os
import platform
import socket
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

SCRIPT = str(Path(__file__).with_name("offline.sh"))


def run(*args, **env):
    return subprocess.run([SCRIPT, *args], capture_output=True, text=True, timeout=30,
                          env={**os.environ, **env})


def connect(host, port, kind="SOCK_STREAM", family="AF_INET"):
    """Python source that prints 'blocked', 'open', or the error number."""
    return (f"import socket,errno\ns=socket.socket(socket.{family},socket.{kind});s.settimeout(3)\n"
            f"try: s.connect(({host!r},{port}));print('open')\n"
            f"except OSError as e: print('blocked' if e.errno==errno.EPERM else e.errno)")


@unittest.skipUnless(platform.system() == "Darwin", "offline.sh is macOS only")
class Offline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"proxied")

            def log_message(self, *args):
                pass

        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.server.server_port
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def py(self, code, *flags, **env):
        return run(*flags, sys.executable, "-c", code, **env)

    # 192.0.2.1 and 2001:db8::1 are reserved for documentation, so nothing
    # answers there even if the block fails.
    def test_public_addresses_are_refused(self):
        self.assertEqual(self.py(connect("192.0.2.1", 443)).stdout.strip(), "blocked")
        self.assertEqual(self.py(connect("192.0.2.1", 53, "SOCK_DGRAM")).stdout.strip(), "blocked")
        self.assertEqual(self.py(connect("2001:db8::1", 443, family="AF_INET6")).stdout.strip(), "blocked")

    def test_a_child_process_is_blocked_too(self):
        code = f"import subprocess,sys;subprocess.run([sys.executable,'-c',{connect('192.0.2.1', 443)!r}])"
        self.assertEqual(self.py(code).stdout.strip(), "blocked")

    def test_loopback_works_unless_turned_off(self):
        self.assertEqual(self.py(connect("127.0.0.1", self.port)).stdout.strip(), "open")
        self.assertEqual(self.py(connect("127.0.0.1", self.port), "--no-local").stdout.strip(), "blocked")

    def test_a_test_can_start_its_own_server(self):
        code = ("import socket;s=socket.socket();s.bind(('127.0.0.1',0));s.listen();"
                "socket.create_connection(s.getsockname());s.accept();print('ok')")
        self.assertEqual(self.py(code).stdout.strip(), "ok")

    def test_a_local_proxy_does_not_carry_requests_out(self):
        proxy = f"http://127.0.0.1:{self.port}"
        code = ("import urllib.request\n"
                "try: print(urllib.request.urlopen('http://192.0.2.1/',timeout=3).read())\n"
                "except OSError: print('refused')")
        self.assertEqual(self.py(code, HTTP_PROXY=proxy, http_proxy=proxy, NO_PROXY="", no_proxy="").stdout.strip(),
                         "refused")

    def test_exit_code_and_arguments_pass_through(self):
        self.assertEqual(run("/bin/sh", "-c", "exit 7").returncode, 7)
        self.assertEqual(run("/bin/echo", "a b", "$HOME").stdout, "a b $HOME\n")

    def test_no_command_is_an_error(self):
        self.assertEqual(run().returncode, 2)
        self.assertEqual(run("--no-local").returncode, 2)


if __name__ == "__main__":
    unittest.main()
