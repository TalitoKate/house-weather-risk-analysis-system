# Solar Panel Risk Prototype

## What is Solar Panel Risk?
Solar panel risk refers to the potential for damage, malfunction, or loss associated with solar panels installed on residential properties. This can include risks from weather (hail, wind, storms), improper installation, shading from trees, or lack of maintenance. Assessing solar panel risk helps homeowners and insurers understand the likelihood of issues and take preventive measures.

## How Does This Prototype Work?
This prototype uses deep learning (DETR model) to detect the presence of solar panels on rooftops from satellite images. The detection result is used as a factor in the overall house weather risk analysis.

- **Input:** Satellite image of a house
- **Output:** Boolean (solar panels detected or not)
- **Model:** DETR (Detection Transformer) trained on a labeled dataset

## How to Use
1. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Train the model:**
   ```bash
   python train_detr.py
   ```
   - The model will be saved in `detr-solar-panels/`.
3. **Run the Flask app:**
   ```bash
   python solar_app.py
   ```
   - Visit [http://localhost:5000](http://localhost:5000)

## Dataset
- Located in `dataset/`
- Source: [Roboflow Solar Panel Dataset](https://universe.roboflow.com/house-weather-risk-analysis/solar-panel-qelyp-wpsmj)
- Format: COCO

## Why is Solar Panel Risk Important?
- **Insurance:** Helps insurers assess property risk and set premiums.
- **Homeowners:** Identifies if solar panels are present and at risk from weather or environmental factors.
- **Sustainability:** Encourages safe and effective use of renewable energy. 