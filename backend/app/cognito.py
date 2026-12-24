import boto3
from fastapi import HTTPException

from app.config import settings

_client = boto3.client("cognito-idp", region_name=settings.cognito_region)


def create_user(username: str, password: str) -> str:
    """Create a Cognito user with a permanent password. Returns their `sub`."""
    pool = settings.cognito_user_pool_id
    try:
        resp = _client.admin_create_user(
            UserPoolId=pool,
            Username=username,
            MessageAction="SUPPRESS",  # don't try to email a temporary password
        )
    except _client.exceptions.UsernameExistsException:
        raise HTTPException(409, "that username is taken")

    try:
        _client.admin_set_user_password(
            UserPoolId=pool, Username=username, Password=password, Permanent=True
        )
    except _client.exceptions.InvalidPasswordException:
        # don't leave a half-made account behind
        _client.admin_delete_user(UserPoolId=pool, Username=username)
        raise HTTPException(400, "password was rejected (use at least 8 characters)")

    attrs = {a["Name"]: a["Value"] for a in resp["User"]["Attributes"]}
    return attrs["sub"]


def login(username: str, password: str) -> dict:
    try:
        resp = _client.initiate_auth(
            ClientId=settings.cognito_client_id,
            AuthFlow="USER_PASSWORD_AUTH",
            AuthParameters={"USERNAME": username, "PASSWORD": password},
        )
    except (
        _client.exceptions.NotAuthorizedException,
        _client.exceptions.UserNotFoundException,
    ):
        # same message for both, so nobody can probe which usernames exist
        raise HTTPException(401, "wrong username or password")

    result = resp.get("AuthenticationResult")
    if result is None:
        raise HTTPException(401, "login needs an extra step this app doesn't support")
    return {"access_token": result["AccessToken"], "expires_in": result["ExpiresIn"]}