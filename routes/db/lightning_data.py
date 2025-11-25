from flask import request
from flask_restx import Namespace, Resource, fields, marshal
from services.lightning_data_service import LightningDataService
from routes.db.helpers import get_id_from_dbref

lightning_data_ns = Namespace(
    "Lightning Data",
    description="Lightning data operations",
    path="/lightning-data",
)
lightning_data_service = LightningDataService()

lightning_data_model = lightning_data_ns.model(
    "LightningData",
    {
        "lightning_data_id": fields.String(description="Lightning data ID (UUID)"),
        "environmental_risk_id": fields.String(
            attribute=lambda ld: get_id_from_dbref(ld, "environmental_risk"),
            description="Referenced EnvironmentalRisk ID (UUID)",
        ),
        "average_lightning_probability": fields.Float(
            description="Average lightning probability"
        ),
        "risk_score": fields.Float(description="Lightning risk score"),
        "is_risk_present": fields.Boolean(
            description="Whether lightning risk is present"
        ),
    },
)

lightning_data_input_model = lightning_data_ns.model(
    "LightningDataInput",
    {
        "environmental_risk": fields.String(
            required=True, description="EnvironmentalRisk ID reference"
        ),
        "average_lightning_probability": fields.Float(
            description="Average lightning probability"
        ),
        "risk_score": fields.Float(description="Lightning risk score"),
        "is_risk_present": fields.Boolean(
            description="Whether lightning risk is present"
        ),
    },
)

lightning_data_response = lightning_data_ns.model(
    "LightningDataResponse",
    {
        "lightning_data": fields.Nested(lightning_data_model),
        "status": fields.String(description="Status message"),
    },
)

lightning_data_list_response = lightning_data_ns.model(
    "LightningDataListResponse",
    {
        "lightning_data": fields.List(fields.Nested(lightning_data_model)),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of lightning data records"),
    },
)


@lightning_data_ns.route("")
class LightningDataList(Resource):
    @lightning_data_ns.doc(
        "list_lightning_data", description="Get all lightning data with pagination"
    )
    @lightning_data_ns.param("page", "Page number", type=int, default=1)
    @lightning_data_ns.param(
        "pageSize", "Number of items per page", type=int, default=10
    )
    @lightning_data_ns.param(
        "sort", 'Sort field and direction (e.g., "id:asc")', type=str
    )
    @lightning_data_ns.response(200, "Success", lightning_data_list_response)
    def get(self):
        """Retrieves lightning data records with pagination and sorting"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = lightning_data_service.get_all(page, page_size, sort if sort else None)
        return {
            "lightning_data": (
                marshal(result["items"], lightning_data_model)
                if result["items"]
                else []
            ),
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }

    @lightning_data_ns.doc(
        "create_lightning_data", description="Create a new lightning data record"
    )
    @lightning_data_ns.expect(lightning_data_input_model)
    @lightning_data_ns.response(201, "Lightning data created", lightning_data_response)
    @lightning_data_ns.response(400, "Invalid input")
    def post(self):
        """Creates a new lightning data record"""
        data = request.get_json()
        lightning_data = lightning_data_service.create(data)
        return {
            "status": "Lightning data created",
            "lightning_data": marshal(lightning_data, lightning_data_model),
        }, 201


@lightning_data_ns.route("/<string:id>")
@lightning_data_ns.param("id", "Lightning data identifier")
class LightningDataResource(Resource):
    @lightning_data_ns.doc("get_lightning_data", description="Get lightning data by ID")
    @lightning_data_ns.response(200, "Success", lightning_data_response)
    @lightning_data_ns.response(404, "Lightning data not found")
    def get(self, id):
        """Retrieves lightning data record by ID"""
        lightning_data = lightning_data_service.get_by_id(id)
        if not lightning_data:
            lightning_data_ns.abort(404, "Lightning data not found")
        return {"lightning_data": marshal(lightning_data, lightning_data_model)}

    @lightning_data_ns.doc("update_lightning_data", description="Update lightning data")
    @lightning_data_ns.expect(lightning_data_input_model)
    @lightning_data_ns.response(200, "Lightning data updated", lightning_data_response)
    @lightning_data_ns.response(404, "Lightning data not found")
    def put(self, id):
        """Updates lightning data record by ID"""
        data = request.get_json()
        lightning_data = lightning_data_service.update(id, data)
        if not lightning_data:
            lightning_data_ns.abort(404, "Lightning data not found")
        return {
            "status": "Lightning data updated",
            "lightning_data": marshal(lightning_data, lightning_data_model),
        }

    @lightning_data_ns.doc("delete_lightning_data", description="Delete lightning data")
    @lightning_data_ns.response(200, "Lightning data deleted")
    @lightning_data_ns.response(404, "Lightning data not found")
    def delete(self, id):
        """Deletes lightning data record by ID"""
        success = lightning_data_service.delete(id)
        if not success:
            lightning_data_ns.abort(404, "Lightning data not found")
        return {"status": f"Lightning data with id {id} deleted"}
