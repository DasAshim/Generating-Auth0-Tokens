import requests
import json
import getpass
import sys
import base64
from urllib.parse import urlencode

# Configuration - Your values
DOMAIN = 'dev-g3lkwized2s4pf77.us.auth0.com'
CLIENT_ID = '2FyEETUApOtbxGDlCiI6cDsGLHAbdgtN'
CLIENT_SECRET = 'xQHi0upgCoKnSb1xR_dYcGTG8-RMrBB2UJi73Dov6tE8WCxqSsrEH4RVBUoJZf2p'
AUDIENCE = 'https://django-api.local'

USERNAME = "anna.schmidt@email.de"
PASSWORD = "anna@123"

#
def decode_token(token):
    """Decode JWT token payload for debugging."""
    try:
        parts = token.split('.')
        payload = parts[1]
        padding = 4 - len(payload) % 4
        if padding != 4:
            payload += '=' * padding
        decoded = base64.urlsafe_b64decode(payload)
        return json.loads(decoded)
    except:
        return None


def generate_tokens():
    """Generate tokens using hardcoded variables."""
    url = f'https://{DOMAIN}/oauth/token'

    payload = {
        "grant_type": "password",  # Changed from password-realm
        "username": USERNAME,
        "password": PASSWORD,
        "audience": AUDIENCE,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "scope": "openid profile email"
    }

    headers = {"content-type": "application/json"}

    print(f"📡 Using: {USERNAME}")
    print(f"📡 Sending to: {url}")

    response = requests.post(url, json=payload, headers=headers)
    print(f"📊 Status: {response.status_code}")

    if response.status_code == 200:
        return response.json()
    else:
        print(f"❌ Error Response: {response.text}")
        raise ValueError(f"Failed: {response.status_code} - {response.text}")


def display_tokens_info(data):
    """Display token details."""
    print("\n✅ TOKENS GENERATED SUCCESSFULLY!")
    print("=" * 70)

    # Access Token
    access_token = data['access_token']
    print(f"📋 ACCESS TOKEN:\n{access_token}")
    print("\n🔍 Access Token Claims:")
    access_payload = decode_token(access_token)
    if access_payload:
        print(json.dumps(access_payload, indent=2))

    # ID Token (if present)
    if 'id_token' in data:
        id_token = data['id_token']
        print(f"\n📋 ID TOKEN:\n{id_token}")
        id_payload = decode_token(id_token)
        if id_payload:
            print(json.dumps(id_payload, indent=2))

    print(f"\n📝 Token Details:")
    print(f"Token Type: {data.get('token_type')}")
    print(f"Expires In: {data.get('expires_in', 0)} seconds")
    print(f"Scope: {data.get('scope')}")


if __name__ == "__main__":
    try:
        print("🔐 Generating tokens with hardcoded credentials...")
        tokens = generate_tokens()
        display_tokens_info(tokens)
        print("\n🎉 SUCCESS! Tokens ready to copy-paste.")

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        sys.exit(1)