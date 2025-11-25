from flask import request
from flask_restx import Namespace, Resource, fields, marshal
from services.solar_panel_service import SolarPanelService
from routes.db.helpers import get_id_from_dbref
import base64
from services.solar_panel_data_service import SolarPanelDataService

solar_panels_ns = Namespace(
    "Solar Panels",
    description="Solar panel data operations",
    path="/solar-panels",
)
solar_panel_service = SolarPanelDataService()

solar_panel_model = solar_panels_ns.model(
    "SolarPanel",
    {
        "solar_panel_data_id": fields.String(description="Solar panel data ID (UUID)"),
        "house_risk_id": fields.String(
            attribute=lambda sp: get_id_from_dbref(sp, "house_risk"),
            description="Referenced HouseRisk ID (UUID)",
        ),
        "image_source": fields.String(description="Source of the image"),
        "count": fields.Integer(description="Number of solar panels"),
        "is_risk_present": fields.Boolean(description="Whether risk is present"),
        "image_binary": fields.String(
            description="Base64 encoded binary image data",
            attribute=lambda sp: (
                base64.b64encode(sp.image_binary).decode("utf-8")
                if sp.image_binary
                else None
            ),
        ),
    },
)

solar_panel_input_model = solar_panels_ns.model(
    "SolarPanelInput",
    {
        "house_risk": fields.String(
            required=True, description="HouseRisk ID reference"
        ),
        "image_source": fields.String(
            required=False, description="Source of the image"
        ),
        "count": fields.Integer(required=False, description="Number of solar panels"),
        "is_risk_present": fields.Boolean(
            required=False, description="Whether risk is present"
        ),
        "image_binary": fields.String(
            required=False, description="Base64 encoded binary image data"
        ),
    },
)

solar_panel_response = solar_panels_ns.model(
    "SolarPanelResponse",
    {
        "solar_panel": fields.Nested(solar_panel_model),
        "status": fields.String(description="Status message"),
    },
)

solar_panels_list_response = solar_panels_ns.model(
    "SolarPanelsListResponse",
    {
        "solar_panels": fields.List(fields.Nested(solar_panel_model)),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of solar panels"),
    },
)


@solar_panels_ns.route("")
class SolarPanelsList(Resource):
    @solar_panels_ns.doc(
        "list_solar_panels", description="Get all solar panels with pagination"
    )
    @solar_panels_ns.param("page", "Page number", type=int, default=1)
    @solar_panels_ns.param("pageSize", "Number of items per page", type=int, default=10)
    @solar_panels_ns.param(
        "sort", 'Sort field and direction (e.g., "id:asc")', type=str
    )
    @solar_panels_ns.response(200, "Success", solar_panels_list_response)
    def get(self):
        """Retrieves solar panel data records with pagination and sorting"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = solar_panel_service.get_all(page, page_size, sort if sort else None)
        return {
            "solar_panels": (
                marshal(result["items"], solar_panel_model) if result["items"] else []
            ),
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }

    @solar_panels_ns.doc(
        "create_solar_panel", description="Create a new solar panel record"
    )
    @solar_panels_ns.expect(solar_panel_input_model)
    @solar_panels_ns.response(201, "Solar panel created", solar_panel_response)
    @solar_panels_ns.response(400, "Invalid input")
    def post(self):
        """Creates a new solar panel data record"""
        data = request.get_json()
        solar_panel = solar_panel_service.create(data)
        return {
            "status": "Solar panel created",
            "solar_panel": marshal(solar_panel, solar_panel_model),
        }, 201


@solar_panels_ns.route("/<string:id>")
@solar_panels_ns.param("id", "Solar panel identifier")
class SolarPanel(Resource):
    @solar_panels_ns.doc("get_solar_panel", description="Get a solar panel by ID")
    @solar_panels_ns.response(200, "Success", solar_panel_response)
    @solar_panels_ns.response(404, "Solar panel not found")
    def get(self, id):
        """Retrieves solar panel data record by ID"""
        solar_panel = solar_panel_service.get_by_id(id)
        if not solar_panel:
            solar_panels_ns.abort(404, "Solar panel not found")
        return {"solar_panel": marshal(solar_panel, solar_panel_model)}

    @solar_panels_ns.doc("update_solar_panel", description="Update a solar panel")
    @solar_panels_ns.expect(solar_panel_input_model)
    @solar_panels_ns.response(200, "Solar panel updated", solar_panel_response)
    @solar_panels_ns.response(404, "Solar panel not found")
    def put(self, id):
        """Updates solar panel data record by ID"""
        data = request.get_json()
        solar_panel = solar_panel_service.update(id, data)
        if not solar_panel:
            solar_panels_ns.abort(404, "Solar panel not found")
        return {
            "status": "Solar panel updated",
            "solar_panel": marshal(solar_panel, solar_panel_model),
        }

    @solar_panels_ns.doc("delete_solar_panel", description="Delete a solar panel")
    @solar_panels_ns.response(200, "Solar panel deleted")
    @solar_panels_ns.response(404, "Solar panel not found")
    def delete(self, id):
        """Deletes solar panel data record by ID"""
        success = solar_panel_service.delete(id)
        if not success:
            solar_panels_ns.abort(404, "Solar panel not found")
        return {"status": f"Solar panel with id {id} deleted"}
