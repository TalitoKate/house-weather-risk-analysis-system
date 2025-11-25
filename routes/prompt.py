from flask import request
from flask_restx import Namespace, Resource, fields
import requests
from services.prompt_service import PromptService

prompt_ns = Namespace(
    "Prompt", description="Prompt management endpoints", path="/"
)
prompt_service = PromptService()

prompt_model = prompt_ns.model(
    "Prompt",
    {"prompt": fields.String(required=True, description="Analysis prompt text")},
)

prompt_response = prompt_ns.model(
    "PromptResponse", {"prompt": fields.String(description="Current prompt text")}
)

update_response = prompt_ns.model(
    "UpdateResponse",
    {
        "status": fields.String(description="Status of the update operation"),
        "prompt": fields.String(description="Updated prompt text"),
    },
)


@prompt_ns.route("/prompt")
class PromptResource(Resource):
    @prompt_ns.doc("get_prompt", description="Get the current analysis prompt")
    @prompt_ns.response(200, "Success", prompt_response)
    @prompt_ns.response(500, "Internal server error")
    def get(self):
        """Get the current analysis prompt"""
        try:
            response = requests.get(f"{request.host_url}api/v1/internal/prompt")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            prompt_ns.abort(500, f"Failed to get prompt: {str(e)}")

    @prompt_ns.doc("update_prompt", description="Update the analysis prompt")
    @prompt_ns.expect(prompt_model)
    @prompt_ns.response(200, "Prompt updated successfully", update_response)
    @prompt_ns.response(400, "Invalid prompt data")
    @prompt_ns.response(500, "Internal server error")
    def put(self):
        """Updates the analysis prompt"""
        try:
            data = request.get_json()
            response = requests.put(
                f"{request.host_url}api/v1/internal/prompt", json=data
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            prompt_ns.abort(500, f"Failed to update prompt: {str(e)}")


@prompt_ns.route("/internal/prompt")
@prompt_ns.doc(False)  # Hide from Swagger UI
class InternalPromptResource(Resource):
    def get(self):
        """Internal endpoint to get the current analysis prompt"""
        result = prompt_service.get_prompt()
        return result

    def put(self):
        """Internal endpoint to update the analysis prompt"""
        data = request.get_json()
        result = prompt_service.update_prompt(data)
        return result
