import torch
from torch.utils.data import Dataset
from pycocotools.coco import COCO
from PIL import Image
import os

class COCODataset(Dataset):
    def __init__(self, image_dir, annotation_path):
        self.coco = COCO(annotation_path)
        self.image_dir = image_dir
        self.image_ids = list(self.coco.imgs.keys())

    def __getitem__(self, idx):
        img_id = self.image_ids[idx]
        ann_ids = self.coco.getAnnIds(imgIds=img_id)
        anns = self.coco.loadAnns(ann_ids)
        img_info = self.coco.loadImgs(img_id)[0]

        img_path = os.path.join(self.image_dir, img_info['file_name'])
        image = Image.open(img_path).convert("RGB")

        boxes = []
        labels = []
        for ann in anns:
            x, y, w, h = ann['bbox']
            x_min = x
            y_min = y
            x_max = x + w
            y_max = y + h
            boxes.append([x_min, y_min, x_max, y_max])
            labels.append(ann['category_id'])

        boxes = torch.tensor(boxes, dtype=torch.float32)
        labels = torch.tensor(labels, dtype=torch.int64)

        target = {
            "boxes": boxes,
            "labels": labels,
            "image_id": torch.tensor([img_id])
        }

        return image, target

    def __len__(self):
        return len(self.image_ids)
