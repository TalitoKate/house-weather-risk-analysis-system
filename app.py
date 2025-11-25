import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="torch.nn.modules.module")

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_restx import Api
from database import MongoDBConnectionManager, RiskEvaluation
from routes.frontend import main_ns
from routes.analysis import analysis_ns
from routes.prompt import prompt_ns
from routes.address import address_ns
from services.address_service import AddressService
from routes.db import namespaces
import os

from services.analysis.risk_analysis_service import RiskAnalysisService
from services.orchestrator.property_risk_orchestrator import PropertyRiskOrchestrator

load_dotenv()


def create_app():
    print("Creating Flask application")
    app = Flask(__name__)

    api = Api(
        app,
        version="1.0",
        title="House Risk Analysis API",
        description="API for analyzing house and environmental risks",
        doc="/swagger",
        prefix="/api/v1",
    )

    api.add_namespace(analysis_ns)
    api.add_namespace(prompt_ns)
    api.add_namespace(address_ns)
    api.add_namespace(main_ns)

    for db_ns in namespaces:
        api.add_namespace(db_ns)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/analysis_page")
    def analysis_page():
        address = request.args.get("address")
        if not address:
            return render_template(
                "index.html", error="Please enter a valid address first."
            )

        try:
            address_service = AddressService()
            risk_analysis_service = RiskAnalysisService()
            orchestrator = PropertyRiskOrchestrator()
            parts = [part.strip() for part in address.split(",")]
            if len(parts) != 3:
                return render_template("index.html", error="Invalid address format.")

            street_number, city, postcode = parts
            result = address_service.validate_address(street_number, city, postcode)
            
            house_number = int("".join(filter(str.isdigit, street_number)))
            
            risk_data = orchestrator.collect_risk_data(postcode, house_number)
            
            calculated_risk = risk_analysis_service.calculate_overall_risk(risk_data)["analysis"]
            
            overall_risk = calculated_risk["overallRisk"]["value"]
            tree_risk = calculated_risk["treeRisk"]["value"]
            solar_risk = calculated_risk["solarRisk"]["value"]
            storm_risk = calculated_risk["stormRisk"]["value"]
            
            print("OVERALL RISK: ", overall_risk)
            print("STORM RISK: ", storm_risk)

            if not result["success"]:
                return render_template("index.html", error=result["message"])

            if not result.get("coordinates"):
                return render_template(
                    "index.html",
                    error="Could not determine coordinates for this address.",
                )

            lat = result["coordinates"]["lat"]
            lon = result["coordinates"]["lon"]

            formatted_address = f"{street_number}, {city}, {postcode}"

            return render_template(
                "analysis_page.html", overall_risk=overall_risk, tree_risk=tree_risk, solar_risk=solar_risk, storm_risk=storm_risk, address=formatted_address, lat=lat, lon=lon
            )
        except Exception as e:
            return render_template(
                "index.html", error="Unexpected error occurred. Please try again."
            )

    @app.route("/house-risk-trees")
    def tree_risk_page():
        address = request.args.get("address")
        lat = request.args.get("lat")
        lon = request.args.get("lon")
        tree_risk = request.args.get("tree_risk")
        overall_risk = request.args.get("overall_risk")
        storm_risk = request.args.get("storm_risk")

        if not all([address, lat, lon, tree_risk, overall_risk]):
            return render_template(
                "index.html", error="Missing data for tree risk analysis."
            )

        try:
            lat = float(lat)
            lon = float(lon)
        except ValueError:
            return render_template("index.html", error="Invalid coordinates received.")

        return render_template(
            "house_risk_trees.html",
            tree_risk=tree_risk,
            overall_risk=overall_risk,
            storm_risk=storm_risk,
            address=address,
            lat=lat,
            lon=lon,
            GOOGLE_MAPS_API_KEY=os.getenv("GOOGLE_MAPS_API_KEY"),
        )

    @app.route("/house-risk-solar")
    def solar_risk_page():
        address = request.args.get("address")
        lat = request.args.get("lat")
        lon = request.args.get("lon")
        solar_risk = request.args.get("solar_risk")
        overall_risk = request.args.get("overall_risk")
        storm_risk = request.args.get("storm_risk")
        
        print("SOLAR RISK: ", solar_risk)

        if not all([address, lat, lon, solar_risk, overall_risk]):
            return render_template(
                "index.html", error="Missing data for solar panel analysis."
            )

        try:
            lat = float(lat)
            lon = float(lon)
        except ValueError:
            return render_template("index.html", error="Invalid coordinates received.")

        return render_template(
            "house_risk_solar.html",
            solar_risk=solar_risk,
            overall_risk=overall_risk,
            storm_risk=storm_risk,
            address=address,
            lat=lat,
            lon=lon,
            GOOGLE_MAPS_API_KEY=os.getenv("GOOGLE_MAPS_API_KEY"),
        )

    register_error_handlers(app)

    print("Flask application created successfully")
    return app


def register_error_handlers(app):
    """Register error handlers for the Flask application"""

    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Resource not found"}), 404
        return render_template("index.html", error="Page not found"), 404

    @app.errorhandler(400)
    def bad_request(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Bad request"}), 400
        return render_template("index.html", error="Bad request"), 400

    @app.errorhandler(500)
    def server_error(error):
        print(f"Internal server error: {str(error)}")
        if request.path.startswith("/api/"):
            return jsonify({"error": "Internal server error"}), 500
        return render_template("index.html", error="Internal server error"), 500


if __name__ == "__main__":
    MongoDBConnectionManager(db_name="MongoDB", uri=os.getenv("MONGODB_URI"))
    app = create_app()
    print("Starting Flask development server")
    app.run(debug=True)
