"""
Helper Functions - Utility functions for video analysis and processing
"""

import cv2
import numpy as np

def analyze_video(video_path):
    """Analyze video properties and return basic statistics"""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video file: {video_path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = frame_count / fps
    
    cap.release()
    
    video_info = {
        'fps': fps,
        'frame_count': frame_count,
        'width': width,
        'height': height,
        'duration': duration
    }
    
    print(f"Video Analysis:")
    print(f"  Duration: {duration:.2f} seconds")
    print(f"  FPS: {fps:.2f}")
    print(f"  Resolution: {width}x{height}")
    print(f"  Total Frames: {frame_count}")
    
    return video_info


def detect_coach_boundaries(video_path):
    """Detect boundaries between coaches using edge detection"""
    cap = cv2.VideoCapture(video_path)
    
    coach_boundaries = []
    frame_idx = 0
    
    print("Detecting coach boundaries...")
    
    # Sample frames for boundary detection
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        if frame_idx % 10 == 0:  # Sample every 10th frame
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edges = cv2.Canny(blurred, 50, 150)
            
            # Look for vertical lines (coach separators)
            lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, 
                                   minLineLength=50, maxLineGap=10)
            
            if lines is not None:
                vertical_lines = 0
                for line in lines:
                    x1, y1, x2, y2 = line[0]
                    angle = np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi
                    if abs(angle) > 80 or abs(angle) < 10:
                        vertical_lines += 1
                
                # If many structural lines detected, might be coach boundary
                if vertical_lines > 20:
                    coach_boundaries.append(frame_idx)
        
        frame_idx += 1
        
        # Progress indicator
        if frame_idx % 1000 == 0:
            print(f"  Processed {frame_idx} frames...")
    
    cap.release()
    
    # Filter boundaries that are too close together
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    min_frames_apart = int(3 * fps)
    
    filtered_boundaries = []
    for boundary in coach_boundaries:
        if not filtered_boundaries or (boundary - filtered_boundaries[-1]) > min_frames_apart:
            filtered_boundaries.append(boundary)
    
    print(f"  Detected {len(filtered_boundaries)} potential coach boundaries")
    return filtered_boundaries