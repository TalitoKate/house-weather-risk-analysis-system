from flask import request
from flask_restx import Namespace, Resource, fields, marshal
from services.trees_data_service import TreesDataService
from routes.db.helpers import get_id_from_dbref

trees_data_ns = Namespace(
    "Trees Data", description="Trees data operations", path="/trees-data"
)
trees_data_service = TreesDataService()

trees_data_model = trees_data_ns.model(
    "TreesData",
    {
        "trees_data_id": fields.String(description="Trees data ID (UUID)"),
        "house_risk_id": fields.String(
            attribute=lambda td: get_id_from_dbref(td, "house_risk"),
            description="Referenced HouseRisk ID (UUID)",
        ),
        "trees": fields.List(fields.Raw, description="List of tree dictionaries"),
        "risk_score": fields.Float(description="Tree risk score"),
        "is_risk_present": fields.Boolean(description="Whether risk is present"),
    },
)

trees_data_input_model = trees_data_ns.model(
    "TreesDataInput",
    {
        "house_risk": fields.String(
            required=True, description="HouseRisk ID reference"
        ),
        "trees": fields.List(
            fields.Raw, required=False, description="List of tree dictionaries"
        ),
        "risk_score": fields.Float(required=False, description="Tree risk score"),
        "is_risk_present": fields.Boolean(
            required=False, description="Whether risk is present"
        ),
    },
)

trees_data_response = trees_data_ns.model(
    "TreesDataResponse",
    {
        "trees_data": fields.Nested(trees_data_model),
        "status": fields.String(description="Status message"),
    },
)

trees_data_list_response = trees_data_ns.model(
    "TreesDataListResponse",
    {
        "trees_data": fields.List(fields.Nested(trees_data_model)),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of trees data records"),
    },
)


@trees_data_ns.route("")
class TreesDataList(Resource):
    @trees_data_ns.doc(
        "list_trees_data", description="Get all trees data with pagination"
    )
    @trees_data_ns.param("page", "Page number", type=int, default=1)
    @trees_data_ns.param("pageSize", "Number of items per page", type=int, default=10)
    @trees_data_ns.param("sort", 'Sort field and direction (e.g., "id:asc")', type=str)
    @trees_data_ns.response(200, "Success", trees_data_list_response)
    def get(self):
        """Retrieves trees data records with pagination and sorting"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = trees_data_service.get_all(page, page_size, sort if sort else None)
        return {
            "trees_data": (
                marshal(result["items"], trees_data_model) if result["items"] else []
            ),
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }

    @trees_data_ns.doc(
        "create_trees_data", description="Create a new trees data record"
    )
    @trees_data_ns.expect(trees_data_input_model)
    @trees_data_ns.response(201, "Trees data created", trees_data_response)
    @trees_data_ns.response(400, "Invalid input")
    def post(self):
        """Creates a new trees data record"""
        data = request.get_json()
        trees_data = trees_data_service.create(data)
        return {
            "status": "Trees data created",
            "trees_data": marshal(trees_data, trees_data_model),
        }, 201


@trees_data_ns.route("/<string:id>")
@trees_data_ns.param("id", "Trees data identifier")
class TreesDataResource(Resource):
    @trees_data_ns.doc("get_trees_data", description="Get trees data by ID")
    @trees_data_ns.response(200, "Success", trees_data_response)
    @trees_data_ns.response(404, "Trees data not found")
    def get(self, id):
        """Retrieves trees data record by ID"""
        trees_data = trees_data_service.get_by_id(id)
        if not trees_data:
            trees_data_ns.abort(404, "Trees data not found")
        return {"trees_data": marshal(trees_data, trees_data_model)}

    @trees_data_ns.doc("update_trees_data", description="Update trees data")
    @trees_data_ns.expect(trees_data_input_model)
    @trees_data_ns.response(200, "Trees data updated", trees_data_response)
    @trees_data_ns.response(404, "Trees data not found")
    def put(self, id):
        """Updates trees data record by ID"""
        data = request.get_json()
        trees_data = trees_data_service.update(id, data)
        if not trees_data:
            trees_data_ns.abort(404, "Trees data not found")
        return {
            "status": "Trees data updated",
            "trees_data": marshal(trees_data, trees_data_model),
        }

    @trees_data_ns.doc("delete_trees_data", description="Delete trees data")
    @trees_data_ns.response(200, "Trees data deleted")
    @trees_data_ns.response(404, "Trees data not found")
    def delete(self, id):
        """Deletes trees data record by ID"""
        success = trees_data_service.delete(id)
        if not success:
            trees_data_ns.abort(404, "Trees data not found")
        return {"status": f"Trees data with id {id} deleted"}
