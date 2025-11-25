from flask import request
from flask_restx import Namespace, Resource, fields, marshal
from routes.db.helpers import get_id_from_dbref
from services.house_risk_service import HouseRiskService


house_risks_ns = Namespace(
    "House Risks", description="House risk operations", path="/house-risks"
)
house_risk_service = HouseRiskService()

house_risk_model = house_risks_ns.model(
    "HouseRisk",
    {
        "house_risk_id": fields.String(description="House risk ID (UUID)"),
        "house_id": fields.String(
            attribute=lambda hr: get_id_from_dbref(hr, "house"),
            description="Referenced House ID (UUID)",
        ),
    },
)

house_risk_input_model = house_risks_ns.model(
    "HouseRiskInput",
    {
        "house": fields.String(required=True, description="House ID reference"),
    },
)

house_risk_response = house_risks_ns.model(
    "HouseRiskResponse",
    {
        "house_risk": fields.Nested(house_risk_model),
        "status": fields.String(description="Status message"),
    },
)

house_risks_list_response = house_risks_ns.model(
    "HouseRisksListResponse",
    {
        "house_risks": fields.List(fields.Nested(house_risk_model)),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of house risks"),
    },
)

house_risks_by_house_response = house_risks_ns.model(
    "HouseRisksByHouseResponse",
    {
        "house_risks": fields.List(fields.Nested(house_risk_model)),
        "house_id": fields.String(description="House ID"),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of house risks"),
    },
)


@house_risks_ns.route("")
class HouseRisksList(Resource):
    @house_risks_ns.doc(
        "list_house_risks", description="Get all house risks with pagination"
    )
    @house_risks_ns.param("page", "Page number", type=int, default=1)
    @house_risks_ns.param("pageSize", "Number of items per page", type=int, default=10)
    @house_risks_ns.param("sort", 'Sort field and direction (e.g., "id:asc")', type=str)
    @house_risks_ns.response(200, "Success", house_risks_list_response)
    def get(self):
        """Retrieves house risk records with pagination and sorting"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = house_risk_service.get_all(page, page_size, sort if sort else None)
        return {
            "house_risks": (
                marshal(result["items"], house_risk_model) if result["items"] else []
            ),
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }

    @house_risks_ns.doc("create_house_risk", description="Create a new house risk")
    @house_risks_ns.expect(house_risk_input_model)
    @house_risks_ns.response(201, "House risk created", house_risk_response)
    @house_risks_ns.response(400, "Invalid input")
    def post(self):
        """Creates a new house risk record"""
        data = request.get_json()
        house_risk = house_risk_service.create(data)
        return {
            "status": "House risk created",
            "house_risk": marshal(house_risk, house_risk_model),
        }, 201


@house_risks_ns.route("/house/<string:id>")
@house_risks_ns.param("id", "House identifier")
class HouseRisksByHouse(Resource):
    @house_risks_ns.doc(
        "list_house_risks_by_house", description="Get all risks for a specific house"
    )
    @house_risks_ns.param("page", "Page number", type=int, default=1)
    @house_risks_ns.param("pageSize", "Number of items per page", type=int, default=10)
    @house_risks_ns.param("sort", 'Sort field and direction (e.g., "id:asc")', type=str)
    @house_risks_ns.response(200, "Success", house_risks_by_house_response)
    @house_risks_ns.response(404, "House not found")
    def get(self, id):
        """Retrieves house risks for house by ID"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = house_risk_service.get_by_house(
            id, page, page_size, sort if sort else None
        )
        return {
            "house_risks": (
                marshal(result["items"], house_risk_model) if result["items"] else []
            ),
            "house_id": result["house_id"],
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }


@house_risks_ns.route("/<string:id>")
@house_risks_ns.param("id", "House risk identifier")
class HouseRisk(Resource):
    @house_risks_ns.doc("get_house_risk", description="Get a house risk by ID")
    @house_risks_ns.response(200, "Success", house_risk_response)
    @house_risks_ns.response(404, "House risk not found")
    def get(self, id):
        """Retrieves house risk record by ID"""
        house_risk = house_risk_service.get_by_id(id)
        if not house_risk:
            house_risks_ns.abort(404, "House risk not found")
        return {"house_risk": marshal(house_risk, house_risk_model)}

    @house_risks_ns.doc("update_house_risk", description="Update a house risk")
    @house_risks_ns.expect(house_risk_input_model)
    @house_risks_ns.response(200, "House risk updated", house_risk_response)
    @house_risks_ns.response(404, "House risk not found")
    def put(self, id):
        """Updates house risk record by ID"""
        data = request.get_json()
        house_risk = house_risk_service.update(id, data)
        if not house_risk:
            house_risks_ns.abort(404, "House risk not found")
        return {
            "status": "House risk updated",
            "house_risk": marshal(house_risk, house_risk_model),
        }

    @house_risks_ns.doc("delete_house_risk", description="Delete a house risk")
    @house_risks_ns.response(200, "House risk deleted")
    @house_risks_ns.response(404, "House risk not found")
    def delete(self, id):
        """Deletes house risk record by ID"""
        success = house_risk_service.delete(id)
        if not success:
            house_risks_ns.abort(404, "House risk not found")
        return {"status": f"House risk with id {id} deleted"}
