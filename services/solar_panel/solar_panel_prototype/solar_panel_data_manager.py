from database import SolarPanelData, HouseRisk

class SolarPanelDataManager:
    def store_image(self, house_risk_id, image_source, count, is_risk_present, image_binary=None):
        # Find the HouseRisk document by ID
        house_risk = HouseRisk.objects(house_risk_id=house_risk_id).first()
        if not house_risk:
            raise ValueError(f"HouseRisk with id {house_risk_id} not found.")
        # Create and save the SolarPanelData document
        solar_panel_data = SolarPanelData(
            house_risk=house_risk,
            image_source=image_source,
            count=count,
            is_risk_present=is_risk_present,
            image_binary=image_binary
        )
        solar_panel_data.save()
        return solar_panel_data 