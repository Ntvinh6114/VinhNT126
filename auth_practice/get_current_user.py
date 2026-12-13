from fastapi import Header, HTTPException

from helpers.token_helper import get_email_from_token
from helpers.auth_helper import get_user_by_email


def get_current_user(authorization: str = Header(...)):

    if not authorization.startswith("Bearer "):

        raise HTTPException(
            status_code=401,
            detail="Invalid authorization header"
        )

    token = authorization.replace("Bearer ", "")

    email = get_email_from_token(token)

    user = get_user_by_email(email)

    if user is None:

        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user