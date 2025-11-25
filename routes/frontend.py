from flask import Blueprint, render_template, request, jsonify
from flask_restx import Namespace, Resource, fields
from services.address_service import AddressService
from services.email_service import EmailService
import os

main_ns = Namespace("Frontend", description="Frontend pages", path="/")

address_param = main_ns.model(
    "Address",
    {
        "address": fields.String(required=False, description="Address to analyze"),
    },
)


@main_ns.route("/")
class HomePage(Resource):
    @main_ns.doc("get_home_page", description="Renders the home page")
    @main_ns.response(200, "Success")
    def get(self):
        """Displays the home page"""
        return render_template("index.html")


@main_ns.route("/analysis")
class AnalysisRedirect(Resource):
    @main_ns.doc(
        "redirect_analysis",
        description="Redirects to analysis_page with provided address",
    )
    @main_ns.response(302, "Redirect")
    def get(self):
        """Redirects to analysis_page"""
        address = request.args.get("address", "")
        return redirect(url_for("frontend.analysis_page", address=address))


@main_ns.route('/analysis_page')
class AnalysisPage(Resource):
    def get(self):
        """Render the analysis page"""
        address = request.args.get('address')
        if not address:
            return render_template("index.html", error="Please enter a valid address first.")
        
        try:
            address_service = AddressService()
            parts = [part.strip() for part in address.split(',')]
            if len(parts) != 3:
                return render_template("index.html", error="Invalid address format.")
            
            street_number, city, postcode = parts
            result = address_service.validate_address(street_number, city, postcode)
            
            if not result["success"]:
                return render_template("index.html", error=result["message"])
            
            if not result.get("coordinates"):
                return render_template("index.html", error="Could not determine coordinates for this address.")
            
            lat = result["coordinates"]["lat"]
            lon = result["coordinates"]["lon"]
            
            formatted_address = f"{street_number}, {city}, {postcode}"
            
            from services.orchestrator.property_risk_orchestrator import PropertyRiskOrchestrator
            orchestrator = PropertyRiskOrchestrator()
            risk_result = orchestrator.collect_risk_data(postcode, street_number)
            
            if not risk_result.get('success'):
                return render_template("index.html", error=risk_result.get('error', 'Failed to get risk data'))
            
            risk_data = risk_result.get('data', {}).get('data', {})
            storm_risk = risk_data.get('storm_risk', {}).get('value', 0)
            overall_risk = risk_data.get('overall_risk', 0)
            tree_risk = risk_data.get('tree_risk', {}).get('value', 0)
            solar_risk = risk_data.get('solar_risk', {}).get('value', 0)
            
            print(f"Risk Data - Address: {address}")
            risk_data = risk_result.get('data', {}).get('data', {})
            storm_risk = risk_data.get('storm_risk', {}).get('value', 0)
            overall_risk = risk_data.get('overall_risk', 0)
            tree_risk = risk_data.get('tree_risk', {}).get('value', 0)
            solar_risk = risk_data.get('solar_risk', {}).get('value', 0)
            
            storm_risk = int(storm_risk)
            overall_risk = int(overall_risk)
            tree_risk = int(tree_risk)
            solar_risk = int(solar_risk)
            
            print(f"Final Risk Values before template:")
            print(f"Overall Risk: {overall_risk} (type: {type(overall_risk)})")
            print(f"Tree Risk: {tree_risk} (type: {type(tree_risk)})")
            print(f"Storm Risk: {storm_risk} (type: {type(storm_risk)})")
            print(f"Solar Risk: {solar_risk} (type: {type(solar_risk)})")
            
            return render_template("analysis_page.html", 
                                 address=formatted_address, 
                                 lat=lat, 
                                 lon=lon,
                                 storm_risk=storm_risk,
                                 overall_risk=overall_risk,
                                 tree_risk=tree_risk,
                                 solar_risk=solar_risk)
        except Exception as e:
            return render_template("index.html", error="Unexpected error occurred. Please try again.")


@main_ns.route('/house-risk-trees')
class TreeRiskPage(Resource):
    def get(self):
        """Render the tree risk analysis page"""
        address = request.args.get('address')
        lat = request.args.get('lat')
        lon = request.args.get('lon')
        tree_risk = int(request.args.get('tree_risk', 0))
        storm_risk = int(request.args.get('storm_risk', 0))
        overall_risk = int(request.args.get('overall_risk', 0))

        if not all([address, lat, lon]):
            return render_template("index.html", error="Missing data for tree risk analysis.")

        try:
            lat = float(lat)
            lon = float(lon)
        except ValueError:
            return render_template("index.html", error="Invalid coordinates received.")

        return render_template('house_risk_trees.html', 
                               address=address, 
                               lat=lat, 
                               lon=lon,
                               tree_risk=tree_risk,
                               storm_risk=storm_risk,
                               overall_risk=overall_risk,
                               GOOGLE_MAPS_API_KEY=os.getenv('GOOGLE_MAPS_API_KEY'))

@main_ns.route('/house-risk-solar')
class SolarRiskPage(Resource):
    def get(self):
        """Render the solar risk analysis page"""
        address = request.args.get('address')
        lat = request.args.get('lat')
        lon = request.args.get('lon')

        if not all([address, lat, lon]):
            return render_template("index.html", error="Missing data for solar panel analysis.")

        try:
            lat = float(lat)
            lon = float(lon)
        except ValueError:
            return render_template("index.html", error="Invalid coordinates received.")

        return render_template('house_risk_solar.html', 
                             address=address, 
                             lat=lat, 
                             lon=lon,
                             GOOGLE_MAPS_API_KEY=os.getenv('GOOGLE_MAPS_API_KEY'))

@main_ns.route('/send_email')
class SendEmail(Resource):
    def post(self):
        """Send risk report via email"""
        data = request.get_json()
        
        if not data or not all(key in data for key in ['address', 'score', 'pdf', 'to']):
            return jsonify({"success": False, "message": "Missing required parameters"}), 400
            
        try:
            email_service = EmailService()
            email_service.receiver_email = data['to']
            result = email_service.send_risk_report(
                address=data['address'],
                score=data['score'],
                pdf_data=data['pdf']
            )
            return jsonify(result)
        except Exception as e:
            return jsonify({"success": False, "message": str(e)}), 500
