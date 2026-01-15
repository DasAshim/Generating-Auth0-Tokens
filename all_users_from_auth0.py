import json
from datetime import datetime

import requests

AUTH0_DOMAIN = "dev-g3lkwized2s4pf77.us.auth0.com"
CLIENT_ID = "sXar3FGaHLFzykMn7iOc519VXpYpXK2E"  # for m2m
CLIENT_SECRET = "0wkYfJjGJCVCda_JNL4zImW-x_ESwJbWdx9BQQfJU65T0R7CGzGKMLvESY7YKZOf"  # for m2m
API_AUDIENCE = "https://django-api.local"


# WITH CLIENT_SECRET
def get_auth0_management_token(AUTH0_DOMAIN, CLIENT_ID, CLIENT_SECRET):  # Fixed param names
    url = f"https://{AUTH0_DOMAIN}/oauth/token"
    payload = {
        'grant_type': 'client_credentials',
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'audience': f'https://{AUTH0_DOMAIN}/api/v2/'
    }
    response = requests.post(url, data=payload)
    if response.status_code == 200:
        token_data = response.json()
        print(f"Token expires in: {token_data['expires_in']} seconds")
        return token_data['access_token']
    else:
        raise Exception(f"Token failed: {response.text}")


def get_all_auth0_users(domain, access_token, per_page=100):
    url = f"https://{domain}/api/v2/users"
    headers = {'Authorization': f'Bearer {access_token}'}
    all_users = []
    page = 0

    while True:
        params = {'per_page': per_page, 'page': page, 'include_totals': 'true'}
        response = requests.get(url, headers=headers, params=params)

        if response.status_code != 200:
            raise Exception(f"Failed to fetch users: {response.text}")

        data = response.json()
        users = data['users']
        total = data.get('total', 0)

        print(f"Page {page}: {len(users)} users (Total: {total})")
        all_users.extend(users)

        if len(users) < per_page:
            break
        page += 1

    return all_users


if __name__ == "__main__":
    try:
        print("Getting access token...")
        token = get_auth0_management_token(AUTH0_DOMAIN, CLIENT_ID, CLIENT_SECRET)

        print("Fetching ALL users...")
        users = get_all_auth0_users(AUTH0_DOMAIN, token)

        print(f"\n🎉 SUCCESS: Retrieved ALL {len(users)} users!\n")

        # Save to JSON file
        with open(f"auth0_users_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", 'w') as f:
            json.dump(users, f, indent=2)
        print("💾 Saved to JSON file!")

        # Detailed user info
        print("\n📋 USER DETAILS:")
        print("-" * 80)
        for i, user in enumerate(users, 1):
            print(f"{i:2d}. {user.get('email', 'N/A')}")
            print(f"    ID: {user['user_id']}")
            print(f"    Name: {user.get('name', 'N/A')}")
            print(f"    Created: {user.get('created_at', 'N/A')}")
            print()

    except Exception as e:
        print(f"❌ Error: {e}")


def get_all_auth0_users(AUTH0_DOMAIN, access_token, per_page=100):
    """
    Retrieve all users from Auth0 Management API.

    Args:
        domain (str): Auth0 domain
        access_token (str): Management API access token
        per_page (int): Number of users per page (max 100)

    Returns:
        list: List of all users
    """
    url = f"https://{AUTH0_DOMAIN}/api/v2/users"
    headers = {
        'Authorization': f'Bearer {access_token}'
    }

    all_users = []
    page = 0

    while True:
        params = {
            'per_page': per_page,
            'page': page,
            'include_totals': 'true'
        }

        response = requests.get(url, headers=headers, params=params)

        if response.status_code != 200:
            raise Exception(f"Failed to fetch users: {response.text}")

        users = response.json()['users']
        total = response.json().get('total', 0)

        all_users.extend(users)

        # If no more users or we've got all pages
        if len(users) < per_page or len(all_users) >= total:
            break

        page += 1

    return all_users


# Example usage
if __name__ == "__main__":

    try:
        # Step 1: Get Management API token
        print("Getting access token...")
        token = get_auth0_management_token(AUTH0_DOMAIN, CLIENT_ID, CLIENT_SECRET)
        print("✅ Access token obtained!")

        # Step 2: Get all users
        print("Fetching all users...")
        users = get_all_auth0_users(AUTH0_DOMAIN, token)

        print(f"✅ Found {len(users)} users:")

        # Display basic user info
        for i, user in enumerate(users[:5], 1):  # Show first 5 users
            print(f"  {i}. {user.get('email', 'N/A')} (ID: {user['user_id'][:20]}...)")

        if len(users) > 5:
            print(f"  ... and {len(users) - 5} more users")

    except Exception as e:
        print(f"❌ Error: {e}")
