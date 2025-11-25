from flask import Blueprint, request, jsonify, render_template
from flask_restx import Namespace, Resource, fields
import requests
import re
import os
from email.message import EmailMessage
import smtplib
from services.address_service import AddressService
from services.email_service import EmailService
from services.orchestrator.property_risk_orchestrator import PropertyRiskOrchestrator
from services.analysis.risk_analysis_service import RiskAnalysisService
import logging

logger = logging.getLogger(__name__)

address_ns = Namespace('address', description='Address validation and email operations')

# Models for swagger documentation
address_model = address_ns.model('Address', {
    'address': fields.String(required=True, description='Address to validate')
})

email_model = address_ns.model('Email', {
    'address': fields.String(required=True, description='Property address'),
    'score': fields.Float(required=True, description='Risk score'),
    'pdf': fields.String(required=False, description='Base64 encoded PDF')
})

address_service = AddressService()
orchestrator = PropertyRiskOrchestrator()
risk_analyzer = RiskAnalysisService()

@address_ns.route('/validate')
class AddressValidation(Resource):
    @address_ns.expect(address_model)
    @address_ns.response(200, "Address validated")
    @address_ns.response(400, "Invalid address")
    @address_ns.response(500, "Internal server error")
    def post(self):
        """Validates an address and triggers analysis"""
        try:
            data = request.get_json()
            address = data.get('address', '').strip()
            
            if not address:
                return {"success": False, "message": "Address is required"}, 400
                
            # Parse address components
            parts = [part.strip() for part in address.split(',')]
            if len(parts) != 3:
                return {"success": False, "message": "Invalid address format. Please use: street name, city, postcode"}, 400
                
            street_name, city, postcode = parts
            
            # Validate address
            result = address_service.validate_address(street_name, city, postcode)
            if not result["success"]:
                return result, 400
                
            if not result.get("coordinates"):
                return {"success": False, "message": "Could not determine coordinates for this address"}, 400
            
            # For analysis, we'll use a default house number of 1 if none is found
            # This is because some addresses might not have explicit house numbers
            house_number = 1
            
            # Try to extract house number if it exists in the street name
            # Look for patterns like "42" or "42A" at the end of the street name
            house_match = re.search(r'\s+(\d+[A-Za-z]?)$', street_name)
            if house_match:
                house_number = int(''.join(filter(str.isdigit, house_match.group(1))))
            
            # Run analysis using orchestrator
            risk_data = orchestrator.collect_risk_data(postcode, house_number)
            if not risk_data["success"]:
                return {"success": False, "message": f"Analysis failed: {risk_data.get('error', 'Unknown error')}"}, 500
                
            # Calculate overall risk
            analysis_result = risk_analyzer.calculate_overall_risk(risk_data)
            if not analysis_result["success"]:
                return {"success": False, "message": f"Risk analysis failed: {analysis_result.get('error', 'Unknown error')}"}, 500
                
            # Add analysis results to the response
            result["analysis"] = analysis_result["analysis"]
            
            return result
            
        except Exception as e:
            logger.exception("Error in address validation:")
            return {"success": False, "message": str(e)}, 500

@address_ns.route('/send-email')
class EmailSender(Resource):
    @address_ns.expect(email_model)
    def post(self):
        """Send risk analysis report via email"""
        try:
            data = request.get_json()
            email_service = EmailService()
            result = email_service.send_risk_report(
                address=data.get('address'),
                score=data.get('score'),
                pdf_data=data.get('pdf')
            )
            return result
        except Exception as e:
            return {"success": False, "message": str(e)}, 500 