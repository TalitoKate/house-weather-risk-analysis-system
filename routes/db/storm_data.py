from flask import request
from flask_restx import Namespace, Resource, fields, marshal
from services.storm_data_service import StormDataService
from routes.db.helpers import get_id_from_dbref

storm_data_ns = Namespace(
    "Storm Data",
    description="Storm data operations",
    path="/storm-data",
)
storm_data_service = StormDataService()

storm_data_model = storm_data_ns.model(
    "StormData",
    {
        "storm_data_id": fields.String(description="Storm data ID (UUID)"),
        "environmental_risk_id": fields.String(
            attribute=lambda sd: get_id_from_dbref(sd, "environmental_risk"),
            description="Referenced EnvironmentalRisk ID (UUID)",
        ),
        "average_wind": fields.Float(description="Average wind speed"),
        "risk_score": fields.Float(description="Storm risk score"),
        "is_risk_present": fields.Boolean(description="Whether storm risk is present"),
    },
)

storm_data_input_model = storm_data_ns.model(
    "StormDataInput",
    {
        "environmental_risk": fields.String(
            required=True, description="EnvironmentalRisk ID reference"
        ),
        "average_wind": fields.Float(description="Average wind speed"),
        "risk_score": fields.Float(description="Storm risk score"),
        "is_risk_present": fields.Boolean(description="Whether storm risk is present"),
    },
)

storm_data_response = storm_data_ns.model(
    "StormDataResponse",
    {
        "storm_data": fields.Nested(storm_data_model),
        "status": fields.String(description="Status message"),
    },
)

storm_data_list_response = storm_data_ns.model(
    "StormDataListResponse",
    {
        "storm_data": fields.List(fields.Nested(storm_data_model)),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of storm data records"),
    },
)


@storm_data_ns.route("")
class StormDataList(Resource):
    @storm_data_ns.doc(
        "list_storm_data", description="Get all storm data with pagination"
    )
    @storm_data_ns.param("page", "Page number", type=int, default=1)
    @storm_data_ns.param("pageSize", "Number of items per page", type=int, default=10)
    @storm_data_ns.param("sort", 'Sort field and direction (e.g., "id:asc")', type=str)
    @storm_data_ns.response(200, "Success", storm_data_list_response)
    def get(self):
        """Retrieves storm data records with pagination and sorting"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = storm_data_service.get_all(page, page_size, sort if sort else None)
        return {
            "storm_data": (
                marshal(result["items"], storm_data_model) if result["items"] else []
            ),
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }

    @storm_data_ns.doc(
        "create_storm_data", description="Create a new storm data record"
    )
    @storm_data_ns.expect(storm_data_input_model)
    @storm_data_ns.response(201, "Storm data created", storm_data_response)
    @storm_data_ns.response(400, "Invalid input")
    def post(self):
        """Creates a new storm data record"""
        data = request.get_json()
        storm_data = storm_data_service.create(data)
        return {
            "status": "Storm data created",
            "storm_data": marshal(storm_data, storm_data_model),
        }, 201


@storm_data_ns.route("/<string:id>")
@storm_data_ns.param("id", "Storm data identifier")
class StormDataResource(Resource):
    @storm_data_ns.doc("get_storm_data", description="Get storm data by ID")
    @storm_data_ns.response(200, "Success", storm_data_response)
    @storm_data_ns.response(404, "Storm data not found")
    def get(self, id):
        """Retrieves storm data record by ID"""
        storm_data = storm_data_service.get_by_id(id)
        if not storm_data:
            storm_data_ns.abort(404, "Storm data not found")
        return {"storm_data": marshal(storm_data, storm_data_model)}

    @storm_data_ns.doc("update_storm_data", description="Update storm data")
    @storm_data_ns.expect(storm_data_input_model)
    @storm_data_ns.response(200, "Storm data updated", storm_data_response)
    @storm_data_ns.response(404, "Storm data not found")
    def put(self, id):
        """Updates storm data record by ID"""
        data = request.get_json()
        storm_data = storm_data_service.update(id, data)
        if not storm_data:
            storm_data_ns.abort(404, "Storm data not found")
        return {
            "status": "Storm data updated",
            "storm_data": marshal(storm_data, storm_data_model),
        }

    @storm_data_ns.doc("delete_storm_data", description="Delete storm data")
    @storm_data_ns.response(200, "Storm data deleted")
    @storm_data_ns.response(404, "Storm data not found")
    def delete(self, id):
        """Deletes storm data record by ID"""
        success = storm_data_service.delete(id)
        if not success:
            storm_data_ns.abort(404, "Storm data not found")
        return {"status": f"Storm data with id {id} deleted"}
