import json
from datetime import datetime

import requests

AUTH0_DOMAIN = "dev-g3lkwized2s4pf77.us.auth0.com"
CLIENT_ID = "sXar3FGaHLFzykMn7iOc519VXpYpXK2E"  # for m2m
API_AUDIENCE = "https://django-api.local"
PERSONAL_ACCESS_TOKEN = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6Im9STkNKY3plcG5HTVhvRmk2TllUdCJ9.eyJpc3MiOiJodHRwczovL2Rldi1nM2xrd2l6ZWQyczRwZjc3LnVzLmF1dGgwLmNvbS8iLCJzdWIiOiJzWGFyM0ZHYUhMRnp5a01uN2lPYzUxOVZYcFlwWEsyRUBjbGllbnRzIiwiYXVkIjoiaHR0cHM6Ly9kZXYtZzNsa3dpemVkMnM0cGY3Ny51cy5hdXRoMC5jb20vYXBpL3YyLyIsImlhdCI6MTc2ODM4NDE5NywiZXhwIjoxNzY4NDcwNTk3LCJzY29wZSI6InJlYWQ6dXNlcnMgdXBkYXRlOnVzZXJzIGNyZWF0ZTp1c2VycyIsImd0eSI6ImNsaWVudC1jcmVkZW50aWFscyIsImF6cCI6InNYYXIzRkdhSExGenlrTW43aU9jNTE5VlhwWXBYSzJFIn0.ASR53nfau5_kryO1P5HS-MHhE0vM8ZVScJ_Ak3-2m-z85yxrRSKzw8sVBznt6qgn0bFAGpk-fXGuWUf6oB1QXy9VPR3Xosb5kSI6T3_IDOn6wY6D_QVMR_ijXQCMHYS25Mes0ve1-MPYtAc2zaGUFFPs5uU16y-JznQDUt-CD273SK_gtX_lO1F4Br9H3uhVtvjoxZhQkcPcIW80VEwbzuOoPJr_n5avGKhtJxGQ9s7r2rK-bThaK50jiGtYYimNU1A-Wjl16seDqwabncwLRWmkitWR-a7D7Kyx7bPfX-16b6L6zcckRT4vN3-H_bfPLZ56AZT8aj7uhMeFqDf6lg"  # From dashboard


def get_all_auth0_users_pat(AUTH0_DOMAIN, PERSONAL_ACCESS_TOKEN, per_page=100):
    """Get ALL users using Personal Access Token (NO client_secret needed)"""
    url = f"https://{AUTH0_DOMAIN}/api/v2/users"
    headers = {'Authorization': f'Bearer {PERSONAL_ACCESS_TOKEN}'}

    all_users = []
    page = 0

    print("📥 Fetching ALL users...")
    while True:
        params = {'per_page': per_page, 'page': page, 'include_totals': 'true'}
        response = requests.get(url, headers=headers, params=params)

        if response.status_code != 200:
            raise Exception(f"Failed: {response.status_code} - {response.text}")

        data = response.json()
        users = data['users']
        total = data.get('total', 0)

        print(f"📄 Page {page + 1}: {len(users)} users (Total so far: {len(all_users) + len(users)}/{total})")
        all_users.extend(users)

        if len(users) < per_page:
            break
        page += 1

    return all_users


if __name__ == "__main__":
    try:
        # Get ALL users (NO client_secret needed!)
        users = get_all_auth0_users_pat(AUTH0_DOMAIN, PERSONAL_ACCESS_TOKEN)

        print(f"\n🎉 SUCCESS: Retrieved ALL {len(users)} users!\n")

        # Save COMPLETE user data to JSON
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"auth0_all_users_complete_{timestamp}.json"

        with open(filename, 'w') as f:
            json.dump(users, f, indent=2, default=str)
        print(f"💾 COMPLETE DATA saved: {filename}")

        # Show detailed user info
        print("\n" + "=" * 100)
        print("📋 COMPLETE USER DATA (First 5 users)")
        print("=" * 100)

        for i, user in enumerate(users[:5], 1):
            print(f"\n👤 USER {i}:")
            print(f"   Email: {user.get('email', 'N/A')}")
            print(f"   ID: {user.get('user_id', 'N/A')}")
            print(f"   Name: {user.get('name', 'N/A')}")
            print(f"   Username: {user.get('username', 'N/A')}")
            print(f"   Created: {user.get('created_at', 'N/A')}")
            print(f"   Updated: {user.get('updated_at', 'N/A')}")
            print(f"   Last Login: {user.get('last_login', 'N/A')}")
            print(f"   Blocked: {user.get('blocked', 'N/A')}")
            print(f"   Email Verified: {user.get('email_verified', 'N/A')}")

            # Show all available fields
            print(f"   ALL FIELDS ({len(user)} total): {list(user.keys())}")

        if len(users) > 5:
            print(f"\n... and {len(users) - 5} more users (FULL data in JSON file)")

    except Exception as e:
        print(f"❌ Error: {e}")


def get_all_auth0_users_pat(AUTH0_DOMAIN, PERSONAL_ACCESS_TOKEN, per_page=100):
    url = f"https://{AUTH0_DOMAIN}/api/v2/users"
    headers = {'Authorization': f'Bearer {PERSONAL_ACCESS_TOKEN}'}

    all_users = []
    page = 0

    while True:
        params = {'per_page': per_page, 'page': page, 'include_totals': 'true'}
        response = requests.get(url, headers=headers, params=params)

        if response.status_code != 200:
            raise Exception(f"Failed: {response.text}")

        data = response.json()
        users = data['users']
        all_users.extend(users)

        print(f"Page {page}: {len(users)} users")
        if len(users) < per_page:
            break
        page += 1

    return all_users


if __name__ == "__main__":
    users = get_all_auth0_users_pat(AUTH0_DOMAIN, PERSONAL_ACCESS_TOKEN)
    print(f"✅ Got {len(users)} users!")
    for user in users[:3]:
        print(f"- {user.get('email')}")

    # Display basic user info
    for i, user in enumerate(users[:5], 1):  # Show first 5 users
        print(f"  {i}. {user.get('email', 'N/A')} (ID: {user['user_id'][:20]}...)")

    if len(users) > 5:
        print(f"  ... and {len(users) - 5} more users")
