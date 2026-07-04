import tensorflow as tf
from tensorflow.keras import layers, models
import numpy as np
import cv2
from sklearn.cluster import KMeans
import os

# 1. GAN structure for Image Enhancement (Generative AI)
def build_gan_generator():
    model = models.Sequential([
        layers.Input(shape=(128, 128, 3)),
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.Conv2D(3, (3, 3), activation='sigmoid', padding='same')
    ])
    return model

# 2. Diagnostic Model (Supervised Learning)
def build_diagnostic_model():
    model = models.Sequential([
        layers.Input(shape=(128, 128, 3)),
        layers.Conv2D(32, (3, 3), activation='relu'),
        layers.MaxPooling2D((2, 2)),
        layers.Flatten(),
        layers.Dense(64, activation='relu'),
        layers.Dense(1, activation='sigmoid') # Binary Diagnosis
    ])
    return model

# 3. K-Means Segmentation (Unsupervised Learning)
def segment_medical_image(image_path):
    img = cv2.imread(image_path)
    if img is None: return None
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Resizing for faster processing during demo
    img = cv2.resize(img, (300, 300)) 
    
    pixel_values = img.reshape((-1, 3))
    pixel_values = np.float32(pixel_values)
    
    # Using 3 clusters: Background, Healthy Tissue, Anomaly
    kmeans = KMeans(n_clusters=3, random_state=0, n_init=10)
    labels = kmeans.fit_predict(pixel_values)
    
    centers = np.uint8(kmeans.cluster_centers_)
    segmented_data = centers[labels.flatten()]
    return segmented_data.reshape(img.shape)

# Utility to initialize and save models to models_storage/
def save_initial_models():
    os.makedirs('models_storage', exist_ok=True)
    
    gen = build_gan_generator()
    gen.save('models_storage/gan_enhancer.h5')
    
    diag = build_diagnostic_model()
    diag.save('models_storage/diagnostic_brain.h5')
    print("✅ Models initialized in models_storage/")

if __name__ == "__main__":
    save_initial_models()