# Import necessary libraries and modules
from flask import Flask, render_template, request
from database import MongoDBConnectionManager, House, HouseRisk
from .pdok_client import PDOKClient
from .validators import AddressValidator
from .map_image import MapImageFetcher
from .solar_panel_detector import SolarPanelDetector
from .solar_panel_data_manager import SolarPanelDataManager
import os
import base64
import logging
from dotenv import load_dotenv
import tempfile

# Load environment variables from .env file
load_dotenv()

# Configure logging for the application
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# === Initialize Flask app and core components ===
app = Flask(__name__)
client = PDOKClient()
data_manager = SolarPanelDataManager()
map_image_fetcher = MapImageFetcher(os.getenv("GOOGLE_MAPS_API_KEY"))
solar_panel_detector = SolarPanelDetector(model_dir="facebook/detr-resnet-50", detection_threshold=0.5)

# === Main route for the web app ===
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        address = request.form.get("address", "").strip()

        # Validate the address input
        if not AddressValidator.is_valid(address):
            return render_template("index.html", error="Please enter a valid address.")

        try:
            # Step 1: Fetch satellite image URL and binary data
            map_url = client.get_image_url_by_address(address)
            image_binary = map_image_fetcher.fetch_image(address)
            image_base64 = base64.b64encode(image_binary).decode("utf-8")

            # Step 2: Retrieve or create House and HouseRisk records
            house = House.objects(postcode=address, house_number="1").first()
            if not house:
                house = House(postcode=address, house_number="1").save()

            house_risk = HouseRisk.objects(house=house).first()
            if not house_risk:
                house_risk = HouseRisk(house=house).save()

            # Step 3: Save image to temporary file for detection
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_file:
                temp_file.write(image_binary)
                temp_file_path = temp_file.name

            try:
                # Step 4: Analyze the image for solar panels
                has_solar_panels = solar_panel_detector.predict(temp_file_path)
                logger.info(
                    f"Detection result for {address}: {'Solar panels detected' if has_solar_panels else 'No solar panels detected'}"
                )
            except Exception as e:
                logger.error(f"Error during solar panel detection: {e}")
                return render_template(
                    "index.html",
                    error="Error during solar panel detection. Please try again.",
                )
            finally:
                # Clean up the temporary file
                os.unlink(temp_file_path)

            # Step 5: Store the image and detection result in the database
            data_manager.store_image(
                house_risk_id=house_risk.house_risk_id,
                image_source=map_url,
                count=1,
                is_risk_present=has_solar_panels,
                image_binary=image_binary,
            )

            # Render the result page with detection outcome
            return render_template(
                "index.html",
                address=address,
                map_url=map_url,
                image_base64=image_base64,
                success="✅ Image analyzed successfully.",
                has_solar_panels=has_solar_panels
            )

        except Exception as e:
            logger.exception("Unexpected error during processing:")
            return render_template(
                "index.html", error="An unexpected error occurred. Please try again."
            )

    # GET request: just render the form
    return render_template("index.html")

# === Main entrypoint for running the app ===
if __name__ == "__main__":
    # Connect to MongoDB before starting the app
    print("Connecting to MongoDB...")
    MongoDBConnectionManager(db_name="MongoDB", uri=os.getenv("MONGODB_URI"))
    print("Starting Flask app on http://localhost:5000/")
    app.run(debug=True)
