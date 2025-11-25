from flask import request
from flask_restx import Namespace, Resource, fields, marshal
from services.environmental_risk_service import EnvironmentalRiskService
from routes.db.helpers import get_id_from_dbref

from database import House          # где у вас описана модель House
import uuid

environmental_risks_ns = Namespace(
    "Environmental Risks",
    description="Environmental risk operations",
    path="/environmental-risks",
)
environmental_risk_service = EnvironmentalRiskService()

environmental_risk_model = environmental_risks_ns.model(
    "EnvironmentalRisk",
    {
        "environmental_risk_id": fields.String(
            description="Environmental risk ID (UUID)"
        ),
        "house_id": fields.String(
            attribute=lambda er: get_id_from_dbref(er, "house"),
            description="Referenced House ID (UUID)",
        ),
    },
)

environmental_risk_input_model = environmental_risks_ns.model(
    "EnvironmentalRiskInput",
    {
        "house": fields.String(required=True, description="House ID reference"),
    },
)

environmental_risk_response = environmental_risks_ns.model(
    "EnvironmentalRiskResponse",
    {
        "environmental_risk": fields.Nested(environmental_risk_model),
        "status": fields.String(description="Status message"),
    },
)

environmental_risks_list_response = environmental_risks_ns.model(
    "EnvironmentalRisksListResponse",
    {
        "environmental_risks": fields.List(fields.Nested(environmental_risk_model)),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of environmental risks"),
    },
)

house_environmental_risks_response = environmental_risks_ns.model(
    "HouseEnvironmentalRisksResponse",
    {
        "environmental_risks": fields.List(fields.Nested(environmental_risk_model)),
        "house_id": fields.String(description="House ID"),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of environmental risks"),
    },
)


@environmental_risks_ns.route("")
class EnvironmentalRisksList(Resource):
    @environmental_risks_ns.doc(
        "list_environmental_risks",
        description="Get all environmental risks with pagination",
    )
    @environmental_risks_ns.param("page", "Page number", type=int, default=1)
    @environmental_risks_ns.param(
        "pageSize", "Number of items per page", type=int, default=10
    )
    @environmental_risks_ns.param(
        "sort", 'Sort field and direction (e.g., "id:asc")', type=str
    )
    @environmental_risks_ns.response(200, "Success", environmental_risks_list_response)
    def get(self):
        """Retrieves environmental risk records with pagination and sorting"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = environmental_risk_service.get_all(
            page, page_size, sort if sort else None
        )
        return {
            "environmental_risks": (
                marshal(result["items"], environmental_risk_model)
                if result["items"]
                else []
            ),
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }

    @environmental_risks_ns.doc(
        "create_environmental_risk",
        description="Create a new environmental risk record",
    )
    @environmental_risks_ns.expect(environmental_risk_input_model)
    def post(self):

        data = request.get_json() or {}

        if "house_id" in data:
            try:
                house_obj = House.objects.get(pk=uuid.UUID(data.pop("house_id")))
                data["house"] = house_obj            
            except (House.DoesNotExist, ValueError):
                environmental_risks_ns.abort(400, "Invalid house_id supplied")

        environmental_risk = environmental_risk_service.create(data)
        return {
            "status": "Environmental risk created",
            "environmental_risk": marshal(environmental_risk, environmental_risk_model),
        }, 201
    
    @environmental_risks_ns.expect(environmental_risk_input_model)
    def put(self, id):
    
        data = request.get_json() or {}

        if "house_id" in data:
            try:
                data["house"] = House.objects.get(pk=uuid.UUID(data.pop("house_id")))
            except (House.DoesNotExist, ValueError):
                environmental_risks_ns.abort(400, "Invalid house_id supplied")

        environmental_risk = environmental_risk_service.update(id, data)
        if not environmental_risk:
            environmental_risks_ns.abort(404, "Environmental risk not found")

        return {
            "status": "Environmental risk updated",
            "environmental_risk": marshal(environmental_risk, environmental_risk_model),
    }



    @environmental_risks_ns.response(
        201, "Environmental risk created", environmental_risk_response
    )
    @environmental_risks_ns.response(400, "Invalid input")
    def post(self):
        """Creates a new environmental risk record"""
        data = request.get_json()
        environmental_risk = environmental_risk_service.create(data)
        return {
            "status": "Environmental risk created",
            "environmental_risk": marshal(environmental_risk, environmental_risk_model),
        }, 201


@environmental_risks_ns.route("/house/<string:id>")
@environmental_risks_ns.param("id", "House identifier")
class HouseEnvironmentalRisks(Resource):
    @environmental_risks_ns.doc(
        "list_house_environmental_risks",
        description="Get all environmental risks for a specific house",
    )
    @environmental_risks_ns.param("page", "Page number", type=int, default=1)
    @environmental_risks_ns.param(
        "pageSize", "Number of items per page", type=int, default=10
    )
    @environmental_risks_ns.param(
        "sort", 'Sort field and direction (e.g., "id:asc")', type=str
    )
    @environmental_risks_ns.response(200, "Success", house_environmental_risks_response)
    @environmental_risks_ns.response(404, "House not found")
    def get(self, id):
        """Retrieves environment risks for house by ID"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = environmental_risk_service.get_by_house(
            id, page, page_size, sort if sort else None
        )
        return {
            "environmental_risks": (
                marshal(result["items"], environmental_risk_model)
                if result["items"]
                else []
            ),
            "house_id": result["house_id"],
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }


@environmental_risks_ns.route("/<string:id>")
@environmental_risks_ns.param("id", "Environmental risk identifier")
class EnvironmentalRisk(Resource):
    @environmental_risks_ns.doc(
        "get_environmental_risk", description="Get an environmental risk by ID"
    )
    @environmental_risks_ns.response(200, "Success", environmental_risk_response)
    @environmental_risks_ns.response(404, "Environmental risk not found")
    def get(self, id):
        """Retrieves environmental risk record by ID"""
        environmental_risk = environmental_risk_service.get_by_id(id)
        if not environmental_risk:
            environmental_risks_ns.abort(404, "Environmental risk not found")
        return {
            "environmental_risk": marshal(environmental_risk, environmental_risk_model)
        }

    @environmental_risks_ns.doc(
        "update_environmental_risk", description="Update an environmental risk"
    )
    @environmental_risks_ns.expect(environmental_risk_input_model)
    @environmental_risks_ns.response(
        200, "Environmental risk updated", environmental_risk_response
    )
    @environmental_risks_ns.response(404, "Environmental risk not found")
    def put(self, id):
        """Updates environmental risk record by ID"""
        data = request.get_json()
        environmental_risk = environmental_risk_service.update(id, data)
        if not environmental_risk:
            environmental_risks_ns.abort(404, "Environmental risk not found")
        return {
            "status": "Environmental risk updated",
            "environmental_risk": marshal(environmental_risk, environmental_risk_model),
        }

    @environmental_risks_ns.doc(
        "delete_environmental_risk", description="Delete an environmental risk"
    )
    @environmental_risks_ns.response(200, "Environmental risk deleted")
    @environmental_risks_ns.response(404, "Environmental risk not found")
    def delete(self, id):
        """Deletes environmental risk record by ID"""
        success = environmental_risk_service.delete(id)
        if not success:
            environmental_risks_ns.abort(404, "Environmental risk not found")
        return {"status": f"Environmental risk with id {id} deleted"}
