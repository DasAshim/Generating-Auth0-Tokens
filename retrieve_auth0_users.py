# management/commands/auto_vbt_token.py
import requests
import webbrowser
import urllib.parse
import time
import re
from http.server import HTTPServer, BaseHTTPRequestHandler
from django.core.management.base import BaseCommand


class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Extract code from URL
        query = urllib.parse.urlparse(self.path).query
        params = urllib.parse.parse_qs(query)
        code = params.get('code', [''])[0]

        if code:
            self.server.auth_code = code
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b'<h1>Token captured! You can close this window.</h1>')
        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b'<h1>Missing code parameter</h1>')


class Command(BaseCommand):
    def handle(self, *args, **options):
        domain = 'supplyx.eu.auth0.com'
        client_id = 'h500PaU1BrSKyCKf3siyLnUinBQ7brTK'
        callback_url = 'http://localhost:3000/api/auth/callback'

        print("🚀 Starting automatic Auth0 token generator...")

        # Step 1: Start local callback server
        server = HTTPServer(('localhost', 3000), CallbackHandler)
        server.auth_code = None

        # Run server in background thread
        import threading
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()

        # Step 2: Generate auth URL
        auth_url = f'https://{domain}/authorize?' + urllib.parse.urlencode({
            'client_id': client_id,
            'response_type': 'code',
            'redirect_uri': callback_url,
            'scope': 'openid profile email read:users',  # Management API scope
            'audience': 'https://supplyx.eu.auth0.com/api/v2/'
        })

        print(f"🌐 Opening browser: {auth_url}")
        webbrowser.open(auth_url)

        # Step 3: Wait for callback
        print("⏳ Waiting for login callback... (server running on port 3000)")
        while not server.auth_code:
            time.sleep(0.5)

        code = server.auth_code
        print(f"✅ Got auth code: {code[:20]}...")

        # Step 4: Exchange code for token
        token = self.get_token(domain, client_id, code, callback_url)

        # Step 5: Test token
        self.test_token(token, domain)

        # Step 6: Shutdown server
        server.shutdown()
        print(f"\n💾 SAVE THIS TOKEN TO settings.py:")
        print(f"AUTH0_TOKEN = '{token}'")
        print("\n🎉 TOKEN READY FOR USER FETCHING!")

    def get_token(self, domain, client_id, code, redirect_uri):
        """Exchange code for access token"""
        response = requests.post(f'https://{domain}/oauth/token', data={
            'grant_type': 'authorization_code',
            'client_id': client_id,
            'code': code,
            'redirect_uri': redirect_uri
        })
        response.raise_for_status()
        tokens = response.json()
        return tokens['access_token']

    def test_token(self, token, domain):
        """Verify token works with Management API"""
        headers = {'Authorization': f'Bearer {token}'}
        resp = requests.get(
            f'https://{domain}/api/v2/users?per_page=1',
            headers=headers
        )

        if resp.status_code == 200:
            users = resp.json().get('users', [])
            print(f"✅ TOKEN WORKS! ({len(users)} users accessible)")
        else:
            print(f"❌ TOKEN ERROR: {resp.status_code}")
            print(resp.text)
