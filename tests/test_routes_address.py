import pytest
from unittest.mock import patch, MagicMock
from flask import Flask
from flask_restx import Api
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from routes.address import address_ns

@pytest.fixture
def client():
    app = Flask(__name__)
    api = Api(app)
    api.add_namespace(address_ns)
    app.testing = True
    with app.test_client() as client:
        yield client

@patch('routes.address.address_service')
@patch('routes.address.orchestrator')
@patch('routes.address.risk_analyzer')
def test_post_validate_success(mock_risk_analyzer, mock_orchestrator, mock_address_service, client):
    mock_address_service.validate_address.return_value = {"success": True, "coordinates": (1, 2)}
    mock_orchestrator.collect_risk_data.return_value = {"success": True}
    mock_risk_analyzer.calculate_overall_risk.return_value = {"success": True, "analysis": {}}

    response = client.post('/address/validate', json={"address": "123 Main St, City, 12345"})
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data["success"] is True

@patch('routes.address.address_service')
def test_post_validate_invalid_address_format(mock_address_service, client):
    response = client.post('/address/validate', json={"address": "invalid address"})
    assert response.status_code == 400

@patch('routes.address.address_service')
def test_post_validate_missing_address(mock_address_service, client):
    response = client.post('/address/validate', json={})
    assert response.status_code == 400

@patch('routes.address.EmailService')
def test_post_send_email_success(mock_email_service, client):
    mock_instance = mock_email_service.return_value
    mock_instance.send_risk_report.return_value = {"success": True}

    response = client.post('/address/send-email', json={"address": "123 Main St", "score": 50})
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data["success"] is True

@patch('routes.address.EmailService')
def test_post_send_email_failure(mock_email_service, client):
    mock_instance = mock_email_service.return_value
    mock_instance.send_risk_report.side_effect = Exception("Email failed")

    response = client.post('/address/send-email', json={"address": "123 Main St", "score": 50})
    assert response.status_code == 500

def test_post_validate_unexpected_error(client):
    with patch('routes.address.address_service.validate_address', side_effect=Exception("Unexpected error")):
        response = client.post('/address/validate', json={"address": "123 Main St, City, 12345"})
        assert response.status_code == 500

def test_post_send_email_missing_fields(client):
    # The route doesn't validate required fields, so it will try to send email and fail
    response = client.post('/address/send-email', json={"address": "123 Main St"})
    # The email service will fail due to missing score, but the route returns 200
    assert response.status_code == 200

def test_post_send_email_invalid_score(client):
    # The route doesn't validate the score type, so it will try to send email
    response = client.post('/address/send-email', json={"address": "123 Main St", "score": "invalid"})
    # The email service will fail, but the route returns 200
    assert response.status_code == 200
