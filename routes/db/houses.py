from flask import request
from flask_restx import Namespace, Resource, fields, marshal
from services.house_service import HouseService

houses_ns = Namespace(
    "Houses", description="House management operations", path="/houses"
)
house_service = HouseService()

house_model = houses_ns.model(
    "House",
    {
        "house_id": fields.String(description="House ID (UUID)"),
        "postcode": fields.String(description="Postal code"),
        "house_number": fields.String(description="House number"),
        "geometry": fields.Raw(description="GeoJSON geometry data"),
    },
)

house_input_model = houses_ns.model(
    "HouseInput",
    {
        "postcode": fields.String(required=True, description="Postal code"),
        "house_number": fields.String(required=True, description="House number"),
        "geometry": fields.Raw(required=False, description="GeoJSON geometry data"),
    },
)

house_response = houses_ns.model(
    "HouseResponse",
    {
        "house": fields.Nested(house_model),
        "status": fields.String(description="Status message"),
    },
)

houses_list_response = houses_ns.model(
    "HousesListResponse",
    {
        "houses": fields.List(fields.Nested(house_model)),
        "page": fields.Integer(description="Current page number"),
        "pageSize": fields.Integer(description="Number of items per page"),
        "total": fields.Integer(description="Total number of houses"),
    },
)


@houses_ns.route("")
class HousesList(Resource):
    @houses_ns.doc("list_houses", description="Get all houses with pagination")
    @houses_ns.param("page", "Page number", type=int, default=1)
    @houses_ns.param("pageSize", "Number of items per page", type=int, default=10)
    @houses_ns.param("sort", 'Sort field and direction (e.g., "id:asc")', type=str)
    @houses_ns.response(200, "Success", houses_list_response)
    def get(self):
        """Retrieves house records with pagination and sorting"""
        page = request.args.get("page", 1, type=int)
        page_size = request.args.get("pageSize", 10, type=int)
        sort = request.args.get("sort", "")

        result = house_service.get_all(page, page_size, sort if sort else None)
        return {
            "houses": marshal(result["items"], house_model) if result["items"] else [],
            "page": result["page"],
            "pageSize": result["pageSize"],
            "total": result["total"],
        }

    @houses_ns.doc("create_house", description="Create a new house")
    @houses_ns.expect(house_input_model)
    @houses_ns.response(201, "House created", house_response)
    @houses_ns.response(400, "Invalid input")
    def post(self):
        """Creates a new house record"""
        data = request.get_json()
        house = house_service.create(data)
        return {"status": "House created", "house": marshal(house, house_model)}, 201


@houses_ns.route("/<string:id>")
@houses_ns.param("id", "House identifier")
class House(Resource):
    @houses_ns.doc("get_house", description="Get a house by ID")
    @houses_ns.response(200, "Success", house_response)
    @houses_ns.response(404, "House not found")
    def get(self, id):
        """Retrieves house record by ID"""
        house = house_service.get_by_id(id)
        if not house:
            houses_ns.abort(404, "House not found")
        return {"house": marshal(house, house_model)}

    @houses_ns.doc("update_house", description="Update a house")
    @houses_ns.expect(house_input_model)
    @houses_ns.response(200, "House updated", house_response)
    @houses_ns.response(404, "House not found")
    def put(self, id):
        """Updates house record by ID"""
        data = request.get_json()
        house = house_service.update(id, data)
        if not house:
            houses_ns.abort(404, "House not found")
        return {"status": "House updated", "house": marshal(house, house_model)}

    @houses_ns.doc("delete_house", description="Delete a house")
    @houses_ns.response(200, "House deleted")
    @houses_ns.response(404, "House not found")
    def delete(self, id):
        """Deletes house record by ID"""
        success = house_service.delete(id)
        if not success:
            houses_ns.abort(404, "House not found")
        return {"status": f"House with id {id} deleted"}
