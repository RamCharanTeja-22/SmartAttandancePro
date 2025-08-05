import cv2
import numpy as np
import base64
import json
import logging
from io import BytesIO
from PIL import Image
import os
from sklearn.metrics.pairwise import cosine_similarity
import threading
from concurrent.futures import ThreadPoolExecutor
import time

class FaceRecognitionService:
    def __init__(self):
        # Initialize face detector using OpenCV's pre-trained models
        try:
            # Use built-in cascade file paths
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            if self.face_cascade.empty():
                raise Exception("Could not load frontal face cascade")
                
            # Cache for face encodings to improve performance
            self.encoding_cache = {}
            self.cache_lock = threading.Lock()
            
            # Thread pool for parallel face matching
            self.executor = ThreadPoolExecutor(max_workers=4)
            
            logging.info("Face recognition service initialized successfully")
            
        except Exception as e:
            logging.error(f"Face recognition initialization error: {e}")
            raise

    def extract_face_from_image(self, image_data):
        """Extract face from base64 image data"""
        try:
            # Decode base64 image
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            
            image_bytes = base64.b64decode(image_data)
            image = Image.open(BytesIO(image_bytes))
            
            # Convert to OpenCV format - ensure proper data types
            cv_image = np.array(image)
            if len(cv_image.shape) == 3:
                cv_image = cv2.cvtColor(cv_image, cv2.COLOR_RGB2BGR)
            
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            # Ensure proper data type
            gray = np.uint8(gray)
            
            # Apply histogram equalization for better detection
            gray = cv2.equalizeHist(gray.astype(np.uint8))
            
            # Face detection with optimized parameters
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30),
                maxSize=(300, 300),
                flags=cv2.CASCADE_SCALE_IMAGE
            )
            
            if len(faces) == 0:
                return None, "No face detected. Please ensure good lighting and face is clearly visible"
            
            if len(faces) > 1:
                # Select the largest face
                largest_face = max(faces, key=lambda face: face[2] * face[3])
                faces = [largest_face]
            
            # Extract the face
            (x, y, w, h) = faces[0]
            
            # Add padding around face
            padding = 20
            x = max(0, x - padding)
            y = max(0, y - padding)
            w = min(gray.shape[1] - x, w + 2 * padding)
            h = min(gray.shape[0] - y, h + 2 * padding)
            
            face_roi = gray[y:y+h, x:x+w]
            
            # Resize to standard size
            face_roi = cv2.resize(face_roi, (100, 100))
            
            # Extract features
            face_encoding = self._extract_simple_features(face_roi)
            
            return face_encoding, "Face detected and processed successfully"
            
        except Exception as e:
            logging.error(f"Face extraction error: {e}")
            return None, f"Error processing image: {str(e)}"
    
    def _extract_simple_features(self, face_image):
        """Extract simple but reliable features from face image"""
        try:
            features = []
            
            # Ensure proper data type
            face_image = np.uint8(face_image)
            
            # 1. Raw pixel intensities (normalized)
            normalized_pixels = face_image.flatten() / 255.0
            features.extend(normalized_pixels.tolist())
            
            # 2. Histogram features
            hist = cv2.calcHist([face_image.astype(np.uint8)], [0], None, [256], [0, 256])
            hist_normalized = cv2.normalize(hist, hist).flatten()
            features.extend(hist_normalized.tolist())
            
            # 3. Simple gradient features
            grad_x = cv2.Sobel(face_image.astype(np.uint8), cv2.CV_64F, 1, 0, ksize=3)
            grad_y = cv2.Sobel(face_image.astype(np.uint8), cv2.CV_64F, 0, 1, ksize=3)
            
            # Convert to proper data type
            grad_x = np.uint8(np.absolute(grad_x))
            grad_y = np.uint8(np.absolute(grad_y))
            
            # Gradient histograms
            hist_x = cv2.calcHist([grad_x.astype(np.uint8)], [0], None, [64], [0, 256])
            hist_y = cv2.calcHist([grad_y.astype(np.uint8)], [0], None, [64], [0, 256])
            
            hist_x_norm = cv2.normalize(hist_x, hist_x).flatten()
            hist_y_norm = cv2.normalize(hist_y, hist_y).flatten()
            
            features.extend(hist_x_norm.tolist())
            features.extend(hist_y_norm.tolist())
            
            # 4. Regional features (divide into 4x4 grid)
            if len(face_image.shape) >= 2:
                h, w = face_image.shape[:2]
            else:
                h = w = 100  # fallback
            for i in range(4):
                for j in range(4):
                    start_h = i * h // 4
                    end_h = (i + 1) * h // 4
                    start_w = j * w // 4
                    end_w = (j + 1) * w // 4
                    
                    region = face_image[start_h:end_h, start_w:end_w]
                    region_mean = np.mean(region)
                    region_std = np.std(region)
                    features.extend([region_mean, region_std])
            
            return np.array(features, dtype=np.float32)
            
        except Exception as e:
            logging.error(f"Feature extraction error: {e}")
            return None
    
    def compare_faces(self, face_encoding1, face_encoding2):
        """Compare two face encodings using cosine similarity"""
        try:
            if face_encoding1 is None or face_encoding2 is None:
                return False, 0.0
            
            # Ensure both encodings are numpy arrays
            if not isinstance(face_encoding1, np.ndarray):
                face_encoding1 = np.array(face_encoding1, dtype=np.float32)
            if not isinstance(face_encoding2, np.ndarray):
                face_encoding2 = np.array(face_encoding2, dtype=np.float32)
            
            # Reshape for cosine similarity
            face_encoding1 = face_encoding1.reshape(1, -1)
            face_encoding2 = face_encoding2.reshape(1, -1)
            
            # Calculate cosine similarity
            similarity = cosine_similarity(face_encoding1, face_encoding2)[0][0]
            
            # Convert similarity to confidence percentage
            confidence = float(similarity)
            
            # Determine if it's a match (75% threshold for recognition)
            is_match = confidence > 0.75
            
            return is_match, confidence
            
        except Exception as e:
            logging.error(f"Face comparison error: {e}")
            return False, 0.0
    
    def find_best_match_parallel(self, face_encoding, candidate_encodings, user_ids, threshold=0.85):
        """Find best match using parallel processing for large datasets"""
        try:
            if not candidate_encodings:
                return None, 0.0, None
            
            # For datasets up to 2500 faces, use parallel processing
            def compare_single(idx):
                try:
                    stored_encoding = candidate_encodings[idx]
                    user_id = user_ids[idx]
                    
                    # Convert stored encoding to numpy array
                    if isinstance(stored_encoding, str):
                        stored_array = json.loads(stored_encoding)
                    else:
                        stored_array = stored_encoding
                    
                    is_match, confidence = self.compare_faces(face_encoding, stored_array)
                    return idx, confidence, user_id
                except Exception as e:
                    logging.error(f"Error comparing with user ID {user_ids[idx] if idx < len(user_ids) else 'unknown'}: {e}")
                    return idx, 0.0, user_ids[idx] if idx < len(user_ids) else None
            
            # Use thread pool for parallel comparison
            futures = []
            for idx in range(len(candidate_encodings)):
                future = self.executor.submit(compare_single, idx)
                futures.append(future)
            
            # Collect results
            best_match_idx = None
            highest_confidence = 0.0
            best_user_id = None
            
            for future in futures:
                try:
                    idx, confidence, user_id = future.result(timeout=5)  # 5 second timeout per comparison
                    if confidence > highest_confidence:
                        highest_confidence = confidence
                        best_match_idx = idx
                        best_user_id = user_id
                except Exception as e:
                    logging.error(f"Comparison timeout or error: {e}")
                    continue
            
            return best_match_idx, highest_confidence, best_user_id
            
        except Exception as e:
            logging.error(f"Parallel matching error: {e}")
            return None, 0.0, None
    
    def save_face_photo(self, image_data, username):
        """Save face photo to static directory"""
        try:
            # Create photos directory if it doesn't exist
            photos_dir = os.path.join('static', 'photos')
            os.makedirs(photos_dir, exist_ok=True)
            
            # Decode base64 image
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            
            image_bytes = base64.b64decode(image_data)
            image = Image.open(BytesIO(image_bytes))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Save image
            photo_path = os.path.join(photos_dir, f"{username}.jpg")
            image.save(photo_path, 'JPEG', quality=90)
            
            return photo_path, "Photo saved successfully"
            
        except Exception as e:
            logging.error(f"Photo save error: {e}")
            return None, f"Error saving photo: {str(e)}"

# Global instance
face_service = FaceRecognitionService()