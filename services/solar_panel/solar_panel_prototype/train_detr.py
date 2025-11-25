import torch
from torch.utils.data import DataLoader
from transformers import DetrForObjectDetection, DetrImageProcessor

from coco_dataset import COCODataset  # Import your dataset class

# Custom collate function for DataLoader to handle batches of images and targets
def collate_fn(batch):
    images, targets = list(zip(*batch))
    return images, targets

# Convert targets to COCO format for DETR training
def convert_to_coco_format(targets):
    batch_annotations = []
    for idx, t in enumerate(targets):
        annotations = []
        for bbox, label in zip(t["boxes"], t["labels"]):
            x_min, y_min, x_max, y_max = bbox.tolist()
            width = x_max - x_min
            height = y_max - y_min
            area = width * height
            annotations.append(
                {
                    "bbox": [x_min, y_min, width, height],
                    "category_id": label.item(),
                    "iscrowd": 0,  # Set to 0 if you don't have crowd annotations
                    "area": area,
                }
            )
        batch_annotations.append(
            {
                "image_id": t.get("image_id", idx),  # fallback to idx if no id
                "annotations": annotations,
            }
        )
    return batch_annotations


if __name__ == "__main__":
    # === Configuration ===
    IMAGE_DIR = "./services/solar_panel/solar_panel_prototype/dataset/test"  # Path to images
    ANNOTATION_PATH = "./services/solar_panel/solar_panel_prototype/dataset/test/_annotations.coco.json"  # Path to COCO annotations
    NUM_CLASSES = 1  # Set to your number of classes

    # === Load processor and model ===
    processor = DetrImageProcessor.from_pretrained("facebook/detr-resnet-50")
    model = DetrForObjectDetection.from_pretrained(
        "facebook/detr-resnet-50",
        # num_labels=NUM_CLASSES  # Uncomment if you have more than one class
    )

    # === Prepare dataset and dataloader ===
    dataset = COCODataset(image_dir=IMAGE_DIR, annotation_path=ANNOTATION_PATH)
    dataloader = DataLoader(dataset, batch_size=2, shuffle=True, collate_fn=collate_fn)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    model.train()

    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-5)

    epochs = 5
    for epoch in range(epochs):
        print(f"Epoch {epoch + 1}/{epochs}")
        for batch_idx, (images, targets) in enumerate(dataloader):
            # Convert targets to COCO format for the processor
            annotations = convert_to_coco_format(targets)
            encoding = processor(
                images=images,
                annotations=annotations,
                return_tensors="pt",
                padding=True,
            )
            encoding = processor(
                images=images,
                annotations=annotations,
                return_tensors="pt",
                padding=True,
            )

            pixel_values = encoding.pixel_values.to(device)
            labels = [
                {k: v.to(device) for k, v in t.items()} for t in encoding["labels"]
            ]
            labels = [
                {k: v.to(device) for k, v in t.items()} for t in encoding["labels"]
            ]

            # Forward pass and loss computation
            outputs = model(pixel_values=pixel_values, labels=labels)
            loss = outputs.loss

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            print(f"[{batch_idx + 1}/{len(dataloader)}] Loss: {loss.item():.4f}")

    # Save the trained model and processor
    model.save_pretrained("detr-solar-panels")
    processor.save_pretrained("detr-solar-panels")
    print("Model saved to detr-solar-panels")
