from flask import request, jsonify
from flask_restx import Namespace, Resource, fields
import requests
from services.analysis_service import AnalysisService

analysis_ns = Namespace("Analysis", description="Analysis endpoints", path="/")
analysis_service = AnalysisService()

analysis_request = analysis_ns.model(
    "AnalysisRequest",
    {
        "postalcode": fields.String(
            required=True, description="Postal code to analyze"
        ),
        "factor": fields.String(required=True, description="Analysis factor"),
    },
)

summary_response = analysis_ns.model(
    "SummaryResponse",
    {"summary": fields.String(description="XML summary of the analysis")},
)


@analysis_ns.route("/analyze")
class AnalysisResource(Resource):
    @analysis_ns.doc("run_analysis", description="Runs analysis for a given address")
    @analysis_ns.expect(analysis_request)
    @analysis_ns.response(201, "Analysis initiated")
    @analysis_ns.response(400, "Invalid parameters")
    @analysis_ns.response(500, "Internal server error")
    def post(self):
        """Runs analysis for a given address"""
        try:
            data = request.get_json()
            response = requests.post(
                f"{request.host_url}api/v1/internal/analyze", json=data
            )
            response.raise_for_status()
            return response.json(), 201
        except requests.RequestException as e:
            analysis_ns.abort(500, f"Failed to run analysis: {str(e)}")


@analysis_ns.route("/analyze/summary")
@analysis_ns.param("riskEvaluationId", "Risk evaluation ID")
class AnalysisSummaryResource(Resource):
    @analysis_ns.doc(
        "get_analysis_summary",
        description="Generates and returns a summary report of evaluation in XML",
    )
    @analysis_ns.response(200, "Success", summary_response)
    @analysis_ns.response(404, "Evaluation not found")
    @analysis_ns.response(500, "Internal server error")
    def get(self):
        """Generates and returns a summary report of evaluation in XML"""
        try:
            risk_evaluation_id = request.args.get("riskEvaluationId", "")
            response = requests.get(
                f"{request.host_url}api/v1/internal/analyze/summary",
                params={"riskEvaluationId": risk_evaluation_id},
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            analysis_ns.abort(500, f"Failed to get analysis summary: {str(e)}")


@analysis_ns.route("/internal/analyze")
@analysis_ns.doc(False)  # Hide from Swagger UI
class InternalAnalysisResource(Resource):
    def post(self):
        """Internal endpoint to run analysis"""
        try:
            data = request.get_json()
            result = analysis_service.run_analysis(data)
            return result
        except Exception as e:
            analysis_ns.abort(500, f"Internal analysis error: {str(e)}")


@analysis_ns.route("/internal/analyze/summary")
@analysis_ns.doc(False)  # Hide from Swagger UI
class InternalAnalysisSummaryResource(Resource):
    def get(self):
        """Internal endpoint to generate summary report of evaluation in XML"""
        try:
            risk_evaluation_id = request.args.get("riskEvaluationId", "")
            result = analysis_service.get_analysis_summary(risk_evaluation_id)
            return result
        except Exception as e:
            analysis_ns.abort(500, f"Internal summary error: {str(e)}")
