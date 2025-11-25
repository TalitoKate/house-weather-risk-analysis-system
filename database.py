import uuid
from mongoengine import (
    StringField,
    UUIDField,
    IntField,
    BooleanField,
    FloatField,
    ReferenceField,
    GeoJsonBaseField,
    connect,
    ListField,
    DictField,
    BinaryField,
    DynamicDocument,
)
from threading import Lock


from mongoengine.fields import PointField, StringField, UUIDField

import certifi 
from dotenv import load_dotenv
from mongoengine import connect

load_dotenv()

class MongoDBConnectionManager:
    _instance = None
    _lock = Lock()
    db_name = None
    uri = None

    def __new__(cls, db_name, uri):
        with cls._lock:
            if cls._instance is None:
                connect(
                    db=db_name,
                    host=uri,
                    tls=True,
                    tlsCAFile=certifi.where(),   
                )
                print(f"Connected to {db_name}")
                cls._instance = super(MongoDBConnectionManager, cls).__new__(cls)
                cls._instance.db_name = db_name
                cls._instance.uri = uri
            return cls._instance


class House(DynamicDocument):
    house_id = UUIDField(primary_key=True, binary=False, default=uuid.uuid4)
    postcode = StringField(required=True)
    house_number = StringField(required=True)
    geometry = PointField(geo_json=True, required=True)


class EnvironmentalRisk(DynamicDocument):
    environmental_risk_id = UUIDField(
        primary_key=True, binary=False, default=uuid.uuid4
    )
    house = ReferenceField(House, required=True)


class HouseRisk(DynamicDocument):
    house_risk_id = UUIDField(primary_key=True, binary=False, default=uuid.uuid4)
    house = ReferenceField(House, required=True)


class SolarPanelData(DynamicDocument):
    solar_panel_data_id = UUIDField(primary_key=True, binary=False, default=uuid.uuid4)
    house_risk = ReferenceField(HouseRisk, required=True)
    image_source = StringField()
    count = IntField()
    is_risk_present = BooleanField()
    image_binary = BinaryField()


class TreesData(DynamicDocument):
    trees_data_id = UUIDField(primary_key=True, binary=False, default=uuid.uuid4)
    house_risk = ReferenceField(HouseRisk, required=True)
    trees = ListField(DictField())
    risk_score = FloatField()
    is_risk_present = BooleanField()


class StormData(DynamicDocument):
    storm_data_id = UUIDField(primary_key=True, binary=False, default=uuid.uuid4)
    environmental_risk = ReferenceField(EnvironmentalRisk, required=True)
    average_wind = FloatField()
    risk_score = FloatField()
    is_risk_present = BooleanField()


class LightningData(DynamicDocument):
    lightning_data_id = UUIDField(primary_key=True, binary=False, default=uuid.uuid4)
    environmental_risk = ReferenceField(EnvironmentalRisk, required=True)
    average_lightning_probability = FloatField()
    risk_score = FloatField()
    is_risk_present = BooleanField()


class RiskEvaluation(DynamicDocument):
    risk_evaluation_id = UUIDField(primary_key=True, binary=False, default=uuid.uuid4)
    house = ReferenceField(House, required=True)
    house_score = FloatField()
    environment_score = FloatField()
    description = StringField()
