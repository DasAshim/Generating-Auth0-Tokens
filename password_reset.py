import requests
import json
import sys


AUTH0_DOMAIN = "dev-pwaca.us.auth0.com"
CLIENT_ID = "AXuKoddddddaNKLjbDGOJ8mgWGlg"
CONNECTION = "Username-Password-Authentication"
USER_EMAIL = "akdas.tech@gmail.com"


def validate_config():
    missing = []

    if not AUTH0_DOMAIN or "auth0.com" not in AUTH0_DOMAIN:
        missing.append("AUTH0_DOMAIN")

    if not CLIENT_ID or CLIENT_ID.strip() == "":
        missing.append("CLIENT_ID")

    if not CONNECTION or CONNECTION.strip() == "":
        missing.append("CONNECTION")

    if not USER_EMAIL or "@" not in USER_EMAIL:
        missing.append("USER_EMAIL")

    if missing:
        print("\n❌ Configuration Error")
        print("Missing / invalid values:")
        for m in missing:
            print(f" - {m}")
        print("\nFix configuration and retry.")
        sys.exit(1)
# PASSWORD RESET (EMAIL FLOW)
def trigger_password_reset():
    print("\n" + "=" * 70)
    print(" AUTH0 PASSWORD RESET")
    print("=" * 70)

    validate_config()

    print("🔄 Sending password reset email...")
    print(f"Domain     : {AUTH0_DOMAIN}")
    print(f"Email      : {USER_EMAIL}")
    print(f"Connection : {CONNECTION}")
    print()

    url = f"https://{AUTH0_DOMAIN}/dbconnections/change_password"

    payload = {
        "client_id": CLIENT_ID,
        "email": USER_EMAIL,
        "connection": CONNECTION
    }

    headers = {
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(url, json=payload, headers=headers)

        print("-" * 70)
        print(f"HTTP Status: {response.status_code}")

        if response.status_code == 200:
            print("\n✅ Password reset email sent successfully")
            print(f"📧 Check inbox (and spam) for: {USER_EMAIL}")
            print("\nAuth0 Response:")
            print(response.text.strip('"'))
            return True

        else:
            print("\n❌ Failed to send password reset email")
            print("Response:")
            try:
                print(json.dumps(response.json(), indent=2))
            except Exception:
                print(response.text)

            explain_error(response)
            return False

    except requests.exceptions.ConnectionError:
        print("\n❌ Network error: Unable to reach Auth0")
        print("Check internet and AUTH0_DOMAIN")
        return False

# ERROR INTERPRETER (AUTH0-SPECIFIC)
def explain_error(response):
    print("\n💡 Troubleshooting:")

    try:
        data = response.json()
        msg = str(data.get("error", "")).lower()
    except Exception:
        print("- Invalid response from Auth0")
        return

    if "connection" in msg:
        print("- CONNECTION name is incorrect")
        print("- Use: Username-Password-Authentication")

    elif "client" in msg:
        print("- CLIENT_ID is incorrect")
        print("- Verify Application exists in Auth0")

    elif "user" in msg or "email" in msg:
        print("- User does not exist in Auth0 Database")
        print("- User must be created under Database Authentication")

    else:
        print("- Check Auth0 Dashboard logs")
        print("- Verify Email provider is enabled")


# =====================================================
# MAIN
# =====================================================
def main():
    print("\n" + "=" * 70)
    print(" AUTH0 PASSWORD RESET TOOL")
    print("=" * 70)

    success = trigger_password_reset()

    if success:
        print("\n✅ Done")
    else:
        print("\n❌ Failed")


if __name__ == "__main__":
    main()
