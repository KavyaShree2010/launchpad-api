from flask import request
from flask_jwt_extended import (
    create_access_token,
    jwt_required
)

from models import Project
from extensions import db


def register_routes(app):

    @app.route("/")
    def home():
        return {
            "message": "Welcome to LaunchPad 🚀"
        }

    @app.route("/login", methods=["POST"])
    def login():
        data = request.get_json()

        username = data.get("username")
        password = data.get("password")

        if username == "kavya" and password == "password123":
            access_token = create_access_token(identity=username)

            return {
                "access_token": access_token
            }

        return {
            "message": "Invalid username or password"
        }, 401

    @app.route("/projects", methods=["GET"])
    @jwt_required()
    def get_projects():

        projects = Project.query.all()

        result = []

        for project in projects:
            result.append({
                "id": project.id,
                "name": project.name,
                "description": project.description
            })

        return result

    @app.route("/projects", methods=["POST"])
    def create_project():

        data = request.get_json()

        project = Project(
            name=data["name"],
            description=data["description"]
        )

        db.session.add(project)
        db.session.commit()

        return {
            "message": "Project created successfully!"
        }, 201

    @app.route("/projects/<int:id>", methods=["PUT"])
    def update_project(id):

        project = Project.query.get_or_404(id)

        data = request.get_json()

        project.name = data["name"]
        project.description = data["description"]

        db.session.commit()

        return {
            "message": "Project updated successfully!"
        }

    @app.route("/projects/<int:id>", methods=["DELETE"])
    def delete_project(id):

        project = Project.query.get_or_404(id)

        db.session.delete(project)
        db.session.commit()

        return {
            "message": "Project deleted successfully!"
        }