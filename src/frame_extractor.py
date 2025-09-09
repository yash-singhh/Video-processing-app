"""
Frame Extractor Module - Handles extracting frames from coach videos
"""

import cv2
import os
import numpy as np
from config import VIDEO_CONFIG, NAMING_PATTERNS

class FrameExtractor:
    def __init__(self, train_number):
        self.train_number = train_number
    
    def extract_frames_from_segments(self, segments):
        """Extract frames from all coach segments"""
        print("Extracting frames from coach videos...")
        
        for segment in segments:
            coach_num = segment['coach_number']
            video_path = segment['file_path']
            output_folder = segment['folder_path']
            
            print(f"  Processing coach {coach_num}...")
            
            extracted_frames = self.extract_key_frames(video_path, output_folder, coach_num)
            segment['extracted_frames'] = extracted_frames
            print(f"    Extracted {len(extracted_frames)} frames")
    
    def extract_key_frames(self, video_path, output_folder, coach_number):
        """Extract key representative frames from a video"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"    Error: Cannot open {video_path}")
            return []
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        num_frames = VIDEO_CONFIG['key_frames_per_coach']
        
        # Calculate frame positions for even distribution
        frame_positions = np.linspace(0, total_frames - 1, num_frames, dtype=int)
        
        extracted_frames = []
        
        for i, frame_pos in enumerate(frame_positions):
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_pos)
            ret, frame = cap.read()
            
            if ret:
                filename = NAMING_PATTERNS['frame_image'].format(
                    train_number=self.train_number,
                    coach_number=coach_number,
                    frame_number=i + 1
                )
                filepath = os.path.join(output_folder, filename)
                cv2.imwrite(filepath, frame)
                extracted_frames.append(filepath)
        
        cap.release()
        return extracted_frames