"""
Configuration settings for Train Video Processor
"""

# Video processing settings
VIDEO_CONFIG = {
    'segment_duration': 10,           # seconds per coach if auto-detection fails
    'frame_interval': 30,             # extract every Nth frame
    'key_frames_per_coach': 5,        # number of key frames to extract per coach
    'min_coach_duration': 3,          # minimum duration for a valid coach segment
}

# Detection settings
DETECTION_CONFIG = {
    'door_detection_threshold': 0.1,   # edge density threshold for door classification
    'min_contour_area': 1000,          # minimum area for door contours
    'door_aspect_ratio_min': 0.2,      # minimum aspect ratio for doors
    'door_aspect_ratio_max': 0.8,      # maximum aspect ratio for doors
    'confidence_threshold': 0.5,       # minimum confidence for detections
}

# Output settings
OUTPUT_CONFIG = {
    'save_annotated_frames': True,     # save frames with detection annotations
    'generate_pdf_report': True,       # generate PDF report
    'generate_json_summary': True,     # generate JSON summary
    'video_quality': 'medium',         # output video quality
}

# File naming patterns
NAMING_PATTERNS = {
    'coach_folder': '{train_number}_{coach_number}',
    'coach_video': '{train_number}_{coach_number}.mp4',
    'frame_image': '{train_number}_{coach_number}_{frame_number}.jpg',
    'annotated_image': '{train_number}_{coach_number}_{frame_number}_annotated.jpg',
}