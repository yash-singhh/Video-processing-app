"""
Report Generator Module - Handles creation of PDF reports and JSON summaries
"""

import os
import json
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from config import OUTPUT_CONFIG

class ReportGenerator:
    def __init__(self, train_number):
        self.train_number = train_number
    
    def generate_report(self, segments, detections_data, video_info):
        """Generate comprehensive PDF report"""
        report_path = os.path.join(
            os.path.dirname(segments[0]['folder_path']) if segments else 'output',
            f"{self.train_number}_processing_report.pdf"
        )
        
        print(f"Generating PDF report: {report_path}")
        
        c = canvas.Canvas(report_path, pagesize=A4)
        width, height = A4
        
        # Title
        c.setFont("Helvetica-Bold", 20)
        c.drawString(50, height - 50, f"Train Video Processing Report")
        
        c.setFont("Helvetica", 14)
        c.drawString(50, height - 75, f"Train Number: {self.train_number}")
        c.drawString(50, height - 95, f"Processing Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Video Information
        y_pos = height - 130
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_pos, "Video Information:")
        
        y_pos -= 20
        c.setFont("Helvetica", 11)
        c.drawString(70, y_pos, f"Duration: {video_info['duration']:.2f} seconds")
        y_pos -= 15
        c.drawString(70, y_pos, f"Resolution: {video_info['width']}x{video_info['height']}")
        y_pos -= 15
        c.drawString(70, y_pos, f"Frame Rate: {video_info['fps']:.2f} fps")
        
        # Summary Statistics
        y_pos -= 30
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_pos, "Summary:")
        
        total_doors = sum(data['total_doors'] for data in detections_data.values())
        total_open = sum(data['open_doors'] for data in detections_data.values())
        total_closed = sum(data['closed_doors'] for data in detections_data.values())
        
        y_pos -= 20
        c.setFont("Helvetica", 11)
        c.drawString(70, y_pos, f"Total Coaches Detected: {len(segments)}")
        y_pos -= 15
        c.drawString(70, y_pos, f"Total Door Detections: {total_doors}")
        y_pos -= 15
        c.drawString(70, y_pos, f"Open Doors: {total_open}")
        y_pos -= 15
        c.drawString(70, y_pos, f"Closed Doors: {total_closed}")
        
        # Coach Details
        y_pos -= 30
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_pos, "Coach Analysis:")
        
        for segment in segments:
            coach_num = segment['coach_number']
            
            if y_pos < 100:
                c.showPage()
                y_pos = height - 50
            
            y_pos -= 25
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y_pos, f"Coach {coach_num}:")
            
            y_pos -= 15
            c.setFont("Helvetica", 10)
            c.drawString(70, y_pos, f"Duration: {segment['duration']:.2f} seconds")
            
            if coach_num in detections_data:
                data = detections_data[coach_num]
                y_pos -= 12
                c.drawString(70, y_pos, f"Door Detections: {data['total_doors']}")
                y_pos -= 12
                c.drawString(70, y_pos, f"Open: {data['open_doors']}, Closed: {data['closed_doors']}")
        
        c.save()
        print(f"PDF report saved successfully!")
        return report_path
    
    def create_summary_json(self, segments, detections_data, video_info):
        """Create JSON summary for easy parsing"""
        summary = {
            'train_number': self.train_number,
            'processing_date': datetime.now().isoformat(),
            'video_info': video_info,
            'summary': {
                'total_coaches': len(segments),
                'total_doors': sum(data['total_doors'] for data in detections_data.values()),
                'total_open_doors': sum(data['open_doors'] for data in detections_data.values()),
                'total_closed_doors': sum(data['closed_doors'] for data in detections_data.values())
            },
            'coaches': []
        }
        
        for segment in segments:
            coach_num = segment['coach_number']
            coach_data = {
                'coach_number': coach_num,
                'duration': segment['duration'],
                'start_time': segment['start_time'],
                'end_time': segment['end_time'],
                'video_file': segment['file_path'],
                'detections': detections_data.get(coach_num, {})
            }
            summary['coaches'].append(coach_data)
        
        json_path = os.path.join(
            os.path.dirname(segments[0]['folder_path']) if segments else 'output',
            f"{self.train_number}_summary.json"
        )
        
        with open(json_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"JSON summary saved: {json_path}")
        return json_path