from flask import Blueprint, jsonify
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

from .errors import APIError
from .extensions import db
from .models import User
from .validation import get_json_body, validate_credentials

bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")


@bp.post("/register")
def register():
    username, password = validate_credentials(get_json_body())

    if User.query.filter_by(username=username).first():
        raise APIError(409, "That username is already taken.")

    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@bp.post("/login")
def login():
    data = get_json_body()
    user = User.query.filter_by(username=data.get("username")).first()

    # Same message whether the user exists or not, so attackers can't probe usernames.
    if not user or not user.check_password(str(data.get("password", ""))):
        raise APIError(401, "Invalid username or password.")

    token = create_access_token(identity=str(user.id))
    return jsonify({"access_token": token, "token_type": "Bearer", "expires_in": 3600})


@bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        raise APIError(404, "User not found.")
    return jsonify(user.to_dict())
