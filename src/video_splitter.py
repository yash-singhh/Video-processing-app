"""
Video Splitter Module - Handles splitting train videos into coach segments
"""

import os
import cv2
from moviepy.editor import VideoFileClip
from config import VIDEO_CONFIG, NAMING_PATTERNS

class VideoSplitter:
    def __init__(self, video_path, output_dir, train_number):
        self.video_path = video_path
        self.output_dir = output_dir
        self.train_number = train_number
        
    def split_video(self, boundaries=None):
        """Split video into coach segments"""
        clip = VideoFileClip(self.video_path)
        total_duration = clip.duration
        fps = clip.fps
        
        segments = []
        coach_count = 0
        
        if boundaries and len(boundaries) > 1:
            # Use detected boundaries
            time_boundaries = [b / fps for b in boundaries]
            time_boundaries.insert(0, 0)
            time_boundaries.append(total_duration)
            print(f"Splitting video using {len(boundaries)} detected boundaries...")
        else:
            # Use time-based splitting
            segment_duration = VIDEO_CONFIG['segment_duration']
            time_boundaries = list(range(0, int(total_duration) + 1, segment_duration))
            if time_boundaries[-1] < total_duration:
                time_boundaries.append(total_duration)
            print(f"Splitting video into {segment_duration}-second segments...")
        
        for i in range(len(time_boundaries) - 1):
            start_time = time_boundaries[i]
            end_time = min(time_boundaries[i + 1], total_duration)
            
            # Skip very short segments
            if end_time - start_time < VIDEO_CONFIG['min_coach_duration']:
                continue
            
            coach_count += 1
            
            # Create coach folder
            coach_folder = NAMING_PATTERNS['coach_folder'].format(
                train_number=self.train_number, 
                coach_number=coach_count
            )
            coach_path = os.path.join(self.output_dir, coach_folder)
            os.makedirs(coach_path, exist_ok=True)
            
            # Extract segment
            segment = clip.subclip(start_time, end_time)
            output_file = os.path.join(coach_path, NAMING_PATTERNS['coach_video'].format(
                train_number=self.train_number,
                coach_number=coach_count
            ))
            
            print(f"  Creating coach {coach_count}: {start_time:.1f}s - {end_time:.1f}s")
            
            try:
                segment.write_videofile(output_file, verbose=False, logger=None)
                
                segments.append({
                    'coach_number': coach_count,
                    'start_time': start_time,
                    'end_time': end_time,
                    'duration': end_time - start_time,
                    'file_path': output_file,
                    'folder_path': coach_path
                })
            except Exception as e:
                print(f"  Error creating segment {coach_count}: {e}")
                coach_count -= 1
        
        clip.close()
        print(f"Successfully created {coach_count} coach segments")
        return segments, coach_count