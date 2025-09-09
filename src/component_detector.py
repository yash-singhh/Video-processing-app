"""
Component Detector Module - Handles detection of doors and other components
"""

import cv2
import numpy as np
from config import DETECTION_CONFIG, NAMING_PATTERNS

class ComponentDetector:
    def __init__(self):
        self.config = DETECTION_CONFIG
    
    def process_all_segments(self, segments):
        """Process door detection for all segments"""
        print("Processing component detection...")
        
        all_detections = {}
        
        for segment in segments:
            coach_num = segment['coach_number']
            print(f"  Analyzing coach {coach_num}...")
            
            coach_detections = self.process_coach_segment(segment)
            all_detections[coach_num] = coach_detections
            
            print(f"    Found {coach_detections['total_doors']} door detections")
        
        return all_detections
    
    def process_coach_segment(self, segment):
        """Process detection for a single coach segment"""
        coach_detections = {
            'doors': [],
            'frames': [],
            'total_doors': 0,
            'open_doors': 0,
            'closed_doors': 0
        }
        
        if 'extracted_frames' not in segment:
            return coach_detections
        
        for frame_path in segment['extracted_frames']:
            detections, annotated_img = self.detect_doors(frame_path)
            
            # Save annotated image
            annotated_path = frame_path.replace('.jpg', '_annotated.jpg')
            cv2.imwrite(annotated_path, annotated_img)
            
            # Aggregate detection statistics
            for detection in detections:
                coach_detections['doors'].append(detection)
                coach_detections['total_doors'] += 1
                
                if detection['state'] == 'open':
                    coach_detections['open_doors'] += 1
                elif detection['state'] == 'closed':
                    coach_detections['closed_doors'] += 1
            
            coach_detections['frames'].append({
                'original': frame_path,
                'annotated': annotated_path,
                'detections': len(detections)
            })
        
        return coach_detections
    
    def detect_doors(self, image_path):
        """Detect doors in an image using contour analysis"""
        image = cv2.imread(image_path)
        if image is None:
            return [], image
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        detections = []
        annotated_image = image.copy()
        
        # Filter contours that might be doors
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > self.config['min_contour_area']:
                # Approximate contour
                epsilon = 0.02 * cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, epsilon, True)
                
                # Look for rectangular shapes
                if len(approx) >= 4:
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Check aspect ratio (doors are usually taller than wide)
                    aspect_ratio = float(w) / h
                    if (self.config['door_aspect_ratio_min'] < aspect_ratio < 
                        self.config['door_aspect_ratio_max']):
                        
                        # Draw bounding box
                        cv2.rectangle(annotated_image, (x, y), (x + w, y + h), (0, 255, 0), 2)
                        
                        # Classify door state
                        door_roi = gray[y:y+h, x:x+w]
                        door_state = self.classify_door_state(door_roi)
                        
                        # Add label
                        label = f"Door: {door_state}"
                        cv2.putText(annotated_image, label, (x, y - 10),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                        
                        detections.append({
                            'bbox': [x, y, x + w, y + h],
                            'confidence': 0.8,
                            'state': door_state,
                            'area': area
                        })
        
        return detections, annotated_image
    
    def classify_door_state(self, door_roi):
        """Classify if door is open or closed based on edge density"""
        if door_roi.size == 0:
            return "unknown"
        
        edges = cv2.Canny(door_roi, 50, 150)
        edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
        
        # Simple classification based on edge density
        if edge_density > self.config['door_detection_threshold']:
            return "closed"
        else:
            return "open"