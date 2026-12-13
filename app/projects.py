from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from .errors import APIError
from .extensions import db
from .models import PROJECT_STATUSES, Project
from .validation import get_json_body, get_pagination, validate_project

bp = Blueprint("projects", __name__, url_prefix="/api/v1/projects")


def current_user_id():
    return int(get_jwt_identity())


def get_own_project(project_id):
    """Fetch a project that belongs to the logged-in user.

    Returns 404 (not 403) for other users' projects, so their existence isn't revealed.
    """
    project = Project.query.filter_by(id=project_id, owner_id=current_user_id()).first()
    if not project:
        raise APIError(404, "Project not found.")
    return project


@bp.get("")
@jwt_required()
def list_projects():
    page, per_page = get_pagination()
    query = Project.query.filter_by(owner_id=current_user_id())

    status = request.args.get("status")
    if status:
        if status not in PROJECT_STATUSES:
            raise APIError(400, f"status must be one of: {', '.join(PROJECT_STATUSES)}.")
        query = query.filter_by(status=status)

    result = query.order_by(Project.created_at.desc(), Project.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return jsonify(
        {
            "items": [p.to_dict() for p in result.items],
            "page": page,
            "per_page": per_page,
            "total": result.total,
            "pages": result.pages,
        }
    )


@bp.post("")
@jwt_required()
def create_project():
    data = validate_project(get_json_body())
    project = Project(owner_id=current_user_id(), **data)
    db.session.add(project)
    db.session.commit()
    return jsonify(project.to_dict()), 201


@bp.get("/<int:project_id>")
@jwt_required()
def get_project(project_id):
    return jsonify(get_own_project(project_id).to_dict())


@bp.patch("/<int:project_id>")
@jwt_required()
def update_project(project_id):
    project = get_own_project(project_id)
    for field, value in validate_project(get_json_body(), partial=True).items():
        setattr(project, field, value)
    db.session.commit()
    return jsonify(project.to_dict())


@bp.delete("/<int:project_id>")
@jwt_required()
def delete_project(project_id):
    project = get_own_project(project_id)
    db.session.delete(project)
    db.session.commit()
    return "", 204
