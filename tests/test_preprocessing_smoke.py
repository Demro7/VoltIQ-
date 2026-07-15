"""
Smoke test — verify the preprocessing pipeline runs end-to-end.

Creates a synthetic meter-like image (white digits on a dark LCD-style
background) and runs the full pipeline on it.
"""

import sys
import numpy as np
import cv2

# ---- create a synthetic "meter photo" ----
# Full image: 800x600, mostly grey (simulating a meter body)
img = np.full((600, 800, 3), (180, 180, 180), dtype=np.uint8)

# LCD display area: dark green rectangle at a known position
lcd_x, lcd_y, lcd_w, lcd_h = 200, 150, 400, 120
cv2.rectangle(img, (lcd_x, lcd_y), (lcd_x + lcd_w, lcd_y + lcd_h), (20, 60, 20), -1)

# Draw some "digit" text on the LCD
cv2.putText(
    img, "04521", (lcd_x + 30, lcd_y + 95),
    cv2.FONT_HERSHEY_SIMPLEX, 2.8, (200, 255, 200), 4, cv2.LINE_AA,
)

# Add a simulated glare spot (bright ellipse)
overlay = img.copy()
cv2.ellipse(overlay, (lcd_x + 300, lcd_y + 60), (80, 40), 0, 0, 360, (255, 255, 255), -1)
img = cv2.addWeighted(overlay, 0.3, img, 0.7, 0)

# Save synthetic image
cv2.imwrite("data/raw/synthetic_meter.png", img)
print("  [OK] Synthetic test image saved to data/raw/synthetic_meter.png")

# ---- run the pipeline ----
from preprocessing.pipeline import preprocess, save_stages

bbox = (lcd_x, lcd_y, lcd_w, lcd_h)

result = preprocess(
    image_path="data/raw/synthetic_meter.png",
    bbox=bbox,
    padding=0.05,
    config_path="config.yaml",
)

print(f"  [OK] Pipeline completed successfully")
print(f"    Cropped shape       : {result.cropped.shape}")
print(f"    Perspective applied : {result.perspective.corrected}")
print(f"    Enhanced shape      : {result.enhanced.shape}")

saved = save_stages(result, output_dir="results/preprocessing_demo", prefix="smoke")
print(f"  [OK] {len(saved)} stage images saved\n")
print("All checks passed!")

