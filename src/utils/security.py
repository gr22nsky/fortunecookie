import keyring

SERVICE_NAME = "FortuneCookieApp"
KEY_NAME = "OpenAI_API_Key"

def save_api_key(api_key):
    keyring.set_password(SERVICE_NAME, KEY_NAME, api_key)

def get_api_key():
    return keyring.get_password(SERVICE_NAME, KEY_NAME)

def delete_api_key():
    try:
        keyring.delete_password(SERVICE_NAME, KEY_NAME)
    except keyring.errors.PasswordDeleteError:
        pass
