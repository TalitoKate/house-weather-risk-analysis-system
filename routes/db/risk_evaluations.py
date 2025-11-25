from flask import request
from flask_restx import Namespace, Resource, fields, marshal
from services.risk_evaluation_service import RiskEvaluationService
from routes.db.helpers import get_id_from_dbref

risk_evaluations_ns = Namespace(
    "Risk Evaluations",
    description="Risk evaluation operations",
    path="/risk-evaluations",
)
risk_evaluation_service = RiskEvaluationService()

risk_evaluation_model = risk_evaluations_ns.model(
    "RiskEvaluation",
    {
        "risk_evaluation_id": fields.String(description="Risk evaluation ID (UUID)"),
        "house_id": fields.String(
            attribute=lambda re: get_id_from_dbref(re, "house"),
            description="Referenced House ID (UUID)",
        ),
        "house_score": fields.Float(description="House risk score"),
        "environment_score": fields.Float(description="Environment risk score"),
        "description": fields.String(description="Risk evaluation description"),
    },
)

risk_evaluation_input_model = risk_evaluations_ns.model(
    "RiskEvaluationInput",
    {
        "house": fields.String(required=True, description="House ID reference"),
        "house_score": fields.Float(required=True, description="House risk score"),
        "environment_score": fields.Float(
            required=True, description="Environment risk score"
        ),
        "description": fields.String(
            required=False, description="Risk evaluation description"
        ),
    },
)

risk_evaluation_response = risk_evaluations_ns.model(
    "RiskEvaluationResponse",
    {
        "risk_evaluation": fields.Nested(risk_evaluation_model),
        "status": fields.String(description="Status message"),
    },
)

risk_evaluations_list_response = risk_evaluations_ns.model(
    "RiskEvaluationsListResponse",
    {
        "risk_evaluations": fields.List(fields.Nested(risk_evaluation_model)),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of risk evaluations"),
    },
)

house_risk_evaluations_response = risk_evaluations_ns.model(
    "HouseRiskEvaluationsResponse",
    {
        "risk_evaluations": fields.List(fields.Nested(risk_evaluation_model)),
        "house_id": fields.String(description="House ID"),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of risk evaluations"),
    },
)


@risk_evaluations_ns.route("")
class RiskEvaluationsList(Resource):
    @risk_evaluations_ns.doc(
        "list_risk_evaluations", description="Get all risk evaluations with pagination"
    )
    @risk_evaluations_ns.param("page", "Page number", type=int, default=1)
    @risk_evaluations_ns.param(
        "pageSize", "Number of items per page", type=int, default=10
    )
    @risk_evaluations_ns.param(
        "sort", 'Sort field and direction (e.g., "id:asc")', type=str
    )
    @risk_evaluations_ns.response(200, "Success", risk_evaluations_list_response)
    def get(self):
        """Retrieves risk evaluation records with pagination and sorting"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = risk_evaluation_service.get_all(
            page, page_size, sort if sort else None
        )
        return {
            "risk_evaluations": (
                marshal(result["items"], risk_evaluation_model)
                if result["items"]
                else []
            ),
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }

    @risk_evaluations_ns.doc(
        "create_risk_evaluation", description="Create a new risk evaluation"
    )
    @risk_evaluations_ns.expect(risk_evaluation_input_model)
    @risk_evaluations_ns.response(
        201, "Risk evaluation created", risk_evaluation_response
    )
    @risk_evaluations_ns.response(400, "Invalid input")
    def post(self):
        """Creates a new risk evaluation record"""
        data = request.get_json()
        risk_evaluation = risk_evaluation_service.create(data)
        return {
            "status": "Risk evaluation created",
            "risk_evaluation": marshal(risk_evaluation, risk_evaluation_model),
        }, 201


@risk_evaluations_ns.route("/house/<string:id>")
@risk_evaluations_ns.param("id", "House identifier")
class HouseRiskEvaluations(Resource):
    @risk_evaluations_ns.doc(
        "list_house_risk_evaluations",
        description="Get all risk evaluations for a specific house",
    )
    @risk_evaluations_ns.param("page", "Page number", type=int, default=1)
    @risk_evaluations_ns.param(
        "pageSize", "Number of items per page", type=int, default=10
    )
    @risk_evaluations_ns.param(
        "sort", 'Sort field and direction (e.g., "id:asc")', type=str
    )
    @risk_evaluations_ns.response(200, "Success", house_risk_evaluations_response)
    @risk_evaluations_ns.response(404, "House not found")
    def get(self, id):
        """Retrieves risk evaluation for house by ID"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = risk_evaluation_service.get_by_house(
            id, page, page_size, sort if sort else None
        )
        return {
            "risk_evaluations": (
                marshal(result["items"], risk_evaluation_model)
                if result["items"]
                else []
            ),
            "house_id": result["house_id"],
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }


@risk_evaluations_ns.route("/<string:id>")
@risk_evaluations_ns.param("id", "Risk evaluation identifier")
class RiskEvaluation(Resource):
    @risk_evaluations_ns.doc(
        "get_risk_evaluation", description="Get a risk evaluation by ID"
    )
    @risk_evaluations_ns.response(200, "Success", risk_evaluation_response)
    @risk_evaluations_ns.response(404, "Risk evaluation not found")
    def get(self, id):
        """Retrieves risk evaluation record by ID"""
        risk_evaluation = risk_evaluation_service.get_by_id(id)
        if not risk_evaluation:
            risk_evaluations_ns.abort(404, "Risk evaluation not found")
        return {"risk_evaluation": marshal(risk_evaluation, risk_evaluation_model)}

    @risk_evaluations_ns.doc(
        "update_risk_evaluation", description="Update a risk evaluation"
    )
    @risk_evaluations_ns.expect(risk_evaluation_input_model)
    @risk_evaluations_ns.response(
        200, "Risk evaluation updated", risk_evaluation_response
    )
    @risk_evaluations_ns.response(404, "Risk evaluation not found")
    def put(self, id):
        """Updates risk evaluation record by ID"""
        data = request.get_json()
        risk_evaluation = risk_evaluation_service.update(id, data)
        if not risk_evaluation:
            risk_evaluations_ns.abort(404, "Risk evaluation not found")
        return {
            "status": "Risk evaluation updated",
            "risk_evaluation": marshal(risk_evaluation, risk_evaluation_model),
        }

    @risk_evaluations_ns.doc(
        "delete_risk_evaluation", description="Delete a risk evaluation"
    )
    @risk_evaluations_ns.response(200, "Risk evaluation deleted")
    @risk_evaluations_ns.response(404, "Risk evaluation not found")
    def delete(self, id):
        """Deletes risk evaluation record by ID"""
        success = risk_evaluation_service.delete(id)
        if not success:
            risk_evaluations_ns.abort(404, "Risk evaluation not found")
        return {"status": f"Risk evaluation with id {id} deleted"}
