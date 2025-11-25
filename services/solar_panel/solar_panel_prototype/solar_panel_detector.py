import torch
from PIL import Image
from transformers import DetrForObjectDetection, DetrImageProcessor
import logging

logger = logging.getLogger(__name__)


class SolarPanelDetector:
    def __init__(
        self, model_dir="detr-solar-panels", device=None, detection_threshold=0.5
    ):
        """
        Initialize the detector with model directory, device, and detection threshold.

        Args:
            model_dir (str): Path to the folder containing saved model and processor.
            device (str or None): Device to run on ('cuda' or 'cpu'). Auto-detected if None.
            detection_threshold (float): Minimum confidence score to consider a detection valid.
        """
        self.device = (
            device if device else ("cuda" if torch.cuda.is_available() else "cpu")
        )
        self.detection_threshold = detection_threshold
        logger.info(f"Initializing SolarPanelDetector with device: {self.device}")

        try:
            logger.info(f"Loading model and processor from {model_dir}")
            self.processor = DetrImageProcessor.from_pretrained(model_dir)
            self.model = DetrForObjectDetection.from_pretrained(model_dir)
            self.model.to(self.device)
            self.model.eval()
            logger.info("Model and processor loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load model or processor: {e}")
            raise RuntimeError(
                f"Failed to load model or processor from {model_dir}: {e}"
            )

    def predict(self, image_path):
        """
        Predict if the image contains solar panels.

        Args:
            image_path (str): Path to the input image.

        Returns:
            bool: True if solar panels detected, False otherwise.
        """
        try:
            logger.info(f"Opening image from {image_path}")
            image = Image.open(image_path).convert("RGB")
        except FileNotFoundError:
            logger.error(f"Image file not found at {image_path}")
            raise FileNotFoundError(f"Image file not found at {image_path}")
        except Exception as e:
            logger.error(f"Error opening image: {e}")
            raise RuntimeError(f"Error opening image: {e}")

        try:
            logger.info("Processing image for model input")
            inputs = self.processor(images=image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            logger.info("Running model prediction")
            with torch.no_grad():
                outputs = self.model(**inputs)

            target_sizes = torch.tensor([image.size[::-1]]).to(
                self.device
            )  # (height, width)
            results = self.processor.post_process_object_detection(
                outputs, target_sizes=target_sizes
            )[0]

            scores = results["scores"].cpu().detach()
            labels = results["labels"].cpu().detach()

            # Log detection scores and labels
            logger.info(f"Detection scores: {scores.tolist()}")
            logger.info(f"Detection labels: {labels.tolist()}")

            # Accept both 0 and 1 as solar panel class IDs
            solar_panel_class_ids = {0, 1}
            solar_panel_detected = False
            for score, label in zip(scores, labels):
                if (
                    score >= self.detection_threshold
                    and label.item() in solar_panel_class_ids
                ):
                    solar_panel_detected = True
                    break

            logger.info(
                f"Final detection result: {'Solar panels detected' if solar_panel_detected else 'No solar panels detected'}"
            )
            return solar_panel_detected
        except Exception as e:
            logger.error(f"Error during model prediction: {e}")
            raise RuntimeError(f"Error during model prediction: {e}")


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)

    model_folder = "detr-solar-panels"
    test_image_path = "images/test.jpg"

    detector = SolarPanelDetector(
        model_dir=model_folder, detection_threshold=0.3
    )  # Lowered threshold for testing

    try:
        has_solar_panel = detector.predict(test_image_path)
        if has_solar_panel:
            print(f"✅ Solar panel detected in {test_image_path}")
        else:
            print(f"❌ No solar panel detected in {test_image_path}")
    except Exception as e:
        print(f"Error: {e}")
