# House Weather Risk Analysis System

## Overview
A full-stack system for analyzing weather-related risks for houses in the Netherlands, including:
- **Storm risk** (wind, weather data)
- **Tree risk** (proximity and density of trees)
- **Solar panel risk** (detection from satellite imagery)

The system combines:
- A Flask web app for risk analysis and reporting
- A deep learning prototype for solar panel detection (DETR)
- A Streamlit app for storm risk analysis
- MongoDB for data storage

---

## Table of Contents
- [Features](#features)
- [Architecture](#architecture)
- [Environment Setup](#environment-setup)
- [Configuration: .env File](#configuration-env-file)
- [Solar Panel Detection Prototype (Model Setup)](#solar-panel-detection-prototype-model-setup)
- [Running the Main Flask App](#running-the-main-flask-app)
- [API Documentation (Swagger)](#api-documentation-swagger)
- [Storm Risk Streamlit App](#storm-risk-streamlit-app)
- [Testing & Development Tools](#testing--development-tools)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## Features
- **Address validation** and risk scoring for any Dutch address
- **Satellite image analysis** for solar panel detection
- **Storm risk** calculation using historical wind data
- **Tree risk** based on geospatial data
- **Modern web UI** and API endpoints
- **Modular prototypes** for rapid experimentation

---

## Architecture
```mermaid
graph TD;
    User["User (Web/Streamlit)"] -->|HTTP/API| FlaskApp["Flask Web App"]
    FlaskApp -->|DB| MongoDB[(MongoDB)]
    FlaskApp -->|Service| SolarPanel["Solar Panel Detector"]
    FlaskApp -->|Service| StormRisk["Storm Risk Service"]
    FlaskApp -->|Service| TreeRisk["Tree Risk Service"]
    SolarPanel -->|Model| DETR["DETR Model"]
    StormRisk -->|API| OpenMeteo["Open-Meteo API"]
    TreeRisk -->|API| PDOK["PDOK/Overpass API"]
    User -->|HTTP| Streamlit["Streamlit Storm App"]
    Streamlit -->|DB| MongoDB
```

---

## Environment Setup

### 1. Clone the Repository
```bash
git clone <repo-url>
cd house-weather-risk-analysis-system
```

### 2. Create and Activate a Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Requirements
```bash
pip install -r requirements.txt
```

---

## Configuration: .env File
Create a `.env` file in the project root with the following variables:

```ini
# MongoDB connection string (local or Atlas)
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster-url>/test?retryWrites=true&w=majority

# Google Maps API key (for fetching satellite images and map display)
GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
```

- **MONGODB_URI**: Get this from your MongoDB Atlas dashboard or use `mongodb://localhost:27017/yourdb` for local.
- **GOOGLE_MAPS_API_KEY**: Get from [Google Cloud Console](https://console.cloud.google.com/).

---

## Solar Panel Detection Prototype (Model Setup)

> **IMPORTANT:** Before running the main Flask app, you must train and set up the solar panel detection model. The app will not work without the trained DETR model in place.

### Dataset
- Location: `services/solar_panel/solar_panel_prototype/dataset/`
- Source: [Roboflow Solar Panel Dataset](https://universe.roboflow.com/house-weather-risk-analysis/solar-panel-qelyp-wpsmj)
- Format: COCO (see `README.dataset.txt` for details)

### Training the Model
1. **Install requirements:**
   ```bash
   pip install -r services/solar_panel/solar_panel_prototype/requirements.txt
   ```
2. **Train the DETR model:**
   ```bash
     python services/solar_panel/solar_panel_prototype/train_detr.py
   ```
   - The trained model will be saved to `detr-solar-panels/`.

### Running the Solar Panel Flask App (Prototype)
1. **Ensure your `.env` file is set up.**
2. **Start the app:**
   ```bash
   python services/solar_panel/solar_panel_prototype/solar_app.py
   ```
   - Access at [http://localhost:5000](http://localhost:5000)

---

## Running the Main Flask App

> **Note:** Make sure you have completed the [Solar Panel Detection Prototype (Model Setup)](#solar-panel-detection-prototype-model-setup) section above before running the main app.

1. **Ensure your `.env` file is set up.**
2. **Start the app:**
```bash
python app.py
```
- The app will be available at [http://localhost:5000](http://localhost:5000)

---

## API Documentation (Swagger)

- **Interactive API docs (Swagger UI) are available at:**
  - [http://localhost:5000/api/v1/swagger](http://localhost:5000/api/v1/swagger)
- Use this to explore and test all available API endpoints.

---

## Storm Risk Streamlit App

1. **Install requirements:**
   ```bash
   pip install -r services/storm_data/storm_data_prototype/requirements.txt
   ```
2. **Run the app:**
   ```bash
   streamlit run services/storm_data/storm_data_prototype/storm_app.py
   ```

---

## Testing & Development Tools
- Run tests: `pytest`
- Lint code: `flake8 .`
- Format code: `black .`

---

## Troubleshooting
- **MongoDB connection errors:**
  - Check your `MONGODB_URI` in `.env`.
  - Make sure your database is running and accessible.
- **Google Maps API errors:**
  - Ensure your API key is valid and enabled for Maps Static API.
- **Model not found:**
  - Make sure you have trained the DETR model (`train_detr.py`) and the `detr-solar-panels/` directory exists.
- **Port conflicts:**
  - If port 5000 is in use, set `FLASK_RUN_PORT` or change the port in `app.py`.
- **Virtual environment issues:**
  - Always activate your venv before running commands.

---

## License
- The solar panel dataset is CC BY 4.0 (see dataset README).
- Project code: [Specify your license here] 
