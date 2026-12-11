from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
import webbrowser

from kiteconnect import KiteConnect

from .config import ENV_PATH

HOST = "127.0.0.1"
PORT = 8000


def capture_request_token(login_url: str) -> str | None:
  """Opens the login page and waits for one redirect carrying request_token."""
  captured: dict[str, str | None] = {}

  class CallbackHandler(BaseHTTPRequestHandler):

    def do_GET(self):
      params = parse_qs(urlparse(self.path).query)
      captured["request_token"] = params.get("request_token", [None])[0]
      self.send_response(200)
      self.end_headers()
      self.wfile.write(b"Personal token captured. Close this tab.")

    def log_message(self, format, *args):
      pass

  server = HTTPServer((HOST, PORT), CallbackHandler)
  try:
    webbrowser.open(login_url)
    server.handle_request()
  finally:
    server.server_close()
  return captured.get("request_token")


def login_and_save(api_key: str, api_secret: str) -> None:
  kite = KiteConnect(api_key=api_key)
  request_token = capture_request_token(kite.login_url())
  if not request_token:
    raise RuntimeError(
        f"Missing request_token. Match Redirect URL to http://{HOST}:{PORT}"
    )

  session = kite.generate_session(request_token, api_secret=api_secret)
  ENV_PATH.write_text(
      f"KITE_API_KEY={api_key}\n"
      f"KITE_API_SECRET={api_secret}\n"
      f"KITE_ACCESS_TOKEN={session['access_token']}\n",
      encoding="utf-8",
  )
