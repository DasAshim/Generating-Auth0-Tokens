import requests
import json
import base64

# ============================================
# Configuration - Update these values
# ============================================
AUTH0_DOMAIN = "dev-g3lkwized2s4pf77.us.auth0.com"
CLIENT_ID = "sXar3FGaHLFzykMn7iOc519VXpYpXK2E"
CLIENT_SECRET = "0wkYfJjGJCVCda_JNL4zImW-x_ESwJbWdx9BQQfJU65T0R7CGzGKMLvESY7YKZOf"  # Get from Auth0 Dashboard
API_AUDIENCE = "https://django-api.local"

# User credentials (user you created in Auth0)
USERNAME = "anna.schmidt@email.de"  # Replace with your test user email
PASSWORD = "anna@123"  # Replace with your test user password


def decode_token(token):
    """Decode JWT token to see its contents"""
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None

        # Decode payload
        payload = parts[1]
        padding = 4 - len(payload) % 4
        if padding != 4:
            payload += '=' * padding

        decoded = base64.urlsafe_b64decode(payload)
        return json.loads(decoded)
    except Exception as e:
        print(f"Error decoding token: {e}")
        return None


def get_auth0_token():
    """Get Auth0 token with email"""
    print("🔄 Requesting token from Auth0...")
    print(f"Domain: {AUTH0_DOMAIN}")
    print(f"Username: {USERNAME}")
    print()

    url = f"https://{AUTH0_DOMAIN}/oauth/token"

    payload = {
        "grant_type": "http://auth0.com/oauth/grant-type/password-realm",
        "username": USERNAME,
        "password": PASSWORD,
        "audience": API_AUDIENCE,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "scope": "openid profile email",
        "realm": "Username-Password-Authentication"
    }

    headers = {"content-type": "application/json"}

    try:
        response = requests.post(url, json=payload, headers=headers)

        if response.status_code == 200:
            data = response.json()

            print("✅ Token obtained successfully!\n")
            print("=" * 70)

            # Access Token
            access_token = data['access_token']
            print("📋 ACCESS TOKEN:")
            print(access_token)
            print("\n" + "-" * 70)

            print("\n🔍 Access Token Payload:")
            access_payload = decode_token(access_token)
            if access_payload:
                print(json.dumps(access_payload, indent=2))

                # Check for custom claims with namespace
                namespace = 'https://django-api.local'
                email_claim = f'{namespace}/email'

                if email_claim in access_payload:
                    print(f"\n✅ Email found in access token: {access_payload[email_claim]}")
                elif 'email' in access_payload:
                    print(f"\n✅ Email found in access token: {access_payload['email']}")
                else:
                    print("\n⚠️  Email NOT found in access token")
                    print(f"⚠️  Looking for claim: {email_claim}")
                    print("⚠️  This means the Auth0 Action didn't execute")
                    print("\n💡 Troubleshooting steps:")
                    print("   1. Check Actions → Flows → Login (action should be visible)")
                    print("   2. Verify action is 'Deployed' (green badge)")
                    print("   3. Check Actions → [Your Action] → Logs for errors")
                    print("   4. Make sure trigger is 'Login / Post Login'")

            print("\n" + "=" * 70)

            # ID Token
            if 'id_token' in data:
                id_token = data['id_token']
                print("\n📋 ID TOKEN:")
                print(id_token)
                print("\n" + "-" * 70)

                print("\n🔍 ID Token Payload:")
                id_payload = decode_token(id_token)
                if id_payload:
                    print(json.dumps(id_payload, indent=2))
                    if 'email' in id_payload:
                        print(f"\n✅ Email found in ID token: {id_payload['email']}")

            print("\n" + "=" * 70)
            print("\n📝 Token Info:")
            print(f"Token Type: {data.get('token_type')}")
            print(f"Expires In: {data.get('expires_in')} seconds ({data.get('expires_in') // 60} minutes)")

            return {
                'access_token': access_token,
                'id_token': data.get('id_token'),
                'access_payload': access_payload,
                'id_payload': id_payload if 'id_token' in data else None
            }
        else:
            print(f"❌ Error: {response.status_code}")
            print(json.dumps(response.json(), indent=2))
            return None

    except Exception as e:
        print(f"❌ Exception occurred: {e}")
        return None


def test_django_api(token, api_url="http://localhost:8000/api/test/"):
    """Test the token against your Django API"""
    print("\n" + "=" * 70)
    print("🧪 Testing Django API")
    print("=" * 70)
    print(f"URL: {api_url}")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.get(api_url, headers=headers)

        print(f"\nStatus Code: {response.status_code}")

        if response.status_code == 200:
            print("✅ API call successful!")
            print("\nResponse:")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"❌ API call failed")
            print(f"Response: {response.text}")

    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to Django API")
        print("Make sure your Django server is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    print("\n" + "=" * 70)
    print("           AUTH0 TOKEN GENERATOR FOR DJANGO")
    print("=" * 70)
    print()

    # Check if configuration is set
    if CLIENT_SECRET == "YOUR_CLIENT_SECRET":
        print("⚠️  Please update the configuration in the script:")
        print("   - CLIENT_SECRET (from Auth0 Dashboard)")
        print("   - USERNAME (your test user email)")
        print("   - PASSWORD (your test user password)")
        return

    # Get token
    result = get_auth0_token()

    if result:
        # Ask if user wants to test API
        print("\n" + "=" * 70)
        choice = input("\n🔧 Test token with Django API? (y/n): ").strip().lower()

        if choice == 'y':
            api_url = input("Enter API endpoint (default: http://localhost:8000/api/test/): ").strip()
            if not api_url:
                api_url = "http://localhost:8000/api/test/"

            # Ask which token to use
            token_choice = input("\nUse (1) Access Token or (2) ID Token? (1/2): ").strip()

            if token_choice == '2' and result.get('id_token'):
                test_django_api(result['id_token'], api_url)
            else:
                test_django_api(result['access_token'], api_url)

        print("\n" + "=" * 70)
        print("✅ Done! Copy the token above to use in your requests")
        print("=" * 70)
    else:
        print("\n❌ Failed to get token. Please check the error messages above.")


if __name__ == "__main__":
    main()