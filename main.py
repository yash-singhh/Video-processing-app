

#!/usr/bin/env python3
"""
Train Video Processing System - Main Entry Point
"""

import os
import sys
import argparse
from datetime import datetime
from src.video_splitter import VideoSplitter
from src.frame_extractor import FrameExtractor
from src.component_detector import ComponentDetector
from src.report_generator import ReportGenerator
from utils.helpers import analyze_video, detect_coach_boundaries
import cv2

class TrainVideoProcessor:
    def __init__(self, input_video_path, output_dir, train_number=None):
        self.input_video_path = input_video_path
        self.output_dir = output_dir
        self.train_number = train_number or self.extract_train_number(input_video_path)
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Initialize components
        self.splitter = VideoSplitter(input_video_path, output_dir, self.train_number)
        self.frame_extractor = FrameExtractor(self.train_number)
        self.detector = ComponentDetector()
        self.report_generator = ReportGenerator(self.train_number)
    
    def extract_train_number(self, video_path):
        """Extract train number from filename or use default"""
        filename = os.path.basename(video_path).split('.')[0]
        numbers = ''.join(filter(str.isdigit, filename))
        return numbers if numbers else "12309"
    
    def process_complete_pipeline(self):
        """Run the complete processing pipeline"""
        print("=" * 60)
        print("TRAIN VIDEO PROCESSING SYSTEM")
        print("=" * 60)
        print(f"Input Video: {self.input_video_path}")
        print(f"Output Directory: {self.output_dir}")
        print(f"Train Number: {self.train_number}")
        print()
        
        try:
            # Step 1: Analyze video
            print("STEP 1: Video Analysis")
            print("-" * 30)
            video_info = analyze_video(self.input_video_path)
            print()
            
            # Step 2: Detect coach boundaries
            print("STEP 2: Coach Boundary Detection")
            print("-" * 30)
            boundaries = detect_coach_boundaries(self.input_video_path)
            print()
            
            # Step 3: Split video into segments
            print("STEP 3: Video Splitting")
            print("-" * 30)
            segments, coach_count = self.splitter.split_video(boundaries)
            print()
            
            # Step 4: Extract frames
            print("STEP 4: Frame Extraction")
            print("-" * 30)
            self.frame_extractor.extract_frames_from_segments(segments)
            print()
            
            # Step 5: Process detections
            print("STEP 5: Component Detection")
            print("-" * 30)
            all_detections = self.detector.process_all_segments(segments)
            print()
            
            # Step 6: Generate reports
            print("STEP 6: Report Generation")
            print("-" * 30)
            report_path = self.report_generator.generate_report(segments, all_detections, video_info)
            json_path = self.report_generator.create_summary_json(segments, all_detections, video_info)
            print()
            
            # Final summary
            print("=" * 60)
            print("PROCESSING COMPLETE!")
            print("=" * 60)
            print(f"✓ Processed {coach_count} coaches")
            print(f"✓ Generated comprehensive report")
            print()
            print("Output files:")
            print(f"  • PDF Report: {report_path}")
            print(f"  • JSON Summary: {json_path}")
            print()
            
            return {
                'success': True,
                'coach_count': coach_count,
                'segments': segments,
                'detections': all_detections,
                'report_path': report_path,
                'json_path': json_path
            }
            
        except Exception as e:
            print(f"ERROR: Processing failed - {str(e)}")
            return {'success': False, 'error': str(e)}


def main():
    parser = argparse.ArgumentParser(description='Train Video Processing System')
    parser.add_argument('input_video', help='Path to input video file')
    parser.add_argument('-o', '--output', default='output/processed_videos', 
                       help='Output directory')
    parser.add_argument('-t', '--train_number', help='Train number')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input_video):
        print(f"Error: Input video file not found: {args.input_video}")
        sys.exit(1)
    
    processor = TrainVideoProcessor(args.input_video, args.output, args.train_number)
    results = processor.process_complete_pipeline()
    
    sys.exit(0 if results['success'] else 1)


if __name__ == "__main__":
    main()

    