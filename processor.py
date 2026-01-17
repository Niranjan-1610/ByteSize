import os
import time
import json
import re
import cv2
import numpy as np
import google.generativeai as genai
from moviepy import VideoFileClip
import mediapipe as mp
import whisper

class GeminiProcessor:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash-latest')

    def analyze_video(self, video_path):
        """Uploads video to Gemini and analyzes it to find segments."""
        print(f"Uploading {video_path} to Gemini...")
        video_file = genai.upload_file(path=video_path)
        
        # Wait for processing
        while video_file.state.name == "PROCESSING":
            print("Waiting for video processing...")
            time.sleep(5)
            video_file = genai.get_file(video_file.name)

        if video_file.state.name == "FAILED":
            raise ValueError("Video processing failed due to an unknown error.")

        print("Video processed. Generating analysis...")
        
        prompt = """
        Analyze this video content deeply. Identify exactly 5 "Emotional Peaks" or viral-worthy segments.
        These segments should be high-energy, contain profound moments, or be very engaging.
        Each segment should be between 30 and 60 seconds.
        
        Return the result as a raw JSON list of objects. Do not use Markdown code blocks.
        Each object must have:
        - "start_timestamp": string in "MM:SS" format
        - "end_timestamp": string in "MM:SS" format
        - "description": brief summary of the clip
        - "viral_score": integer 1-10
        """
        
        try:
            response = self.model.generate_content([video_file, prompt], request_options={"timeout": 600})
            print(f"DEBUG: Gemini Response Text: {response.text}")
            clean_json = self._clean_json_string(response.text)
            return json.loads(clean_json)
        except Exception as e:
            print(f"Error in Gemini analysis: {e}")
            return []

    def _clean_json_string(self, json_str):
        """Cleans up the JSON string returned by the model."""
        json_str = re.sub(r'```json', '', json_str)
        json_str = re.sub(r'```', '', json_str)
        return json_str.strip()

class VideoEngine:
    def __init__(self):
        pass # No longer using MediaPipe for face detection

    def process_clips(self, video_path, clips_data, output_dir):
        """Extracts and crops clips based on metadata."""
        original_clip = VideoFileClip(video_path)
        processed_files = []

        for i, clip_meta in enumerate(clips_data):
            try:
                start = self._time_to_seconds(clip_meta['start_timestamp'])
                end = self._time_to_seconds(clip_meta['end_timestamp'])
                
                print(f"DEBUG: Processing clip {i+1} ({clip_meta['start_timestamp']} -> {clip_meta['end_timestamp']})...")
                # Subclip
                print(f"DEBUG: Subclipping...")
                subclip = original_clip.subclipped(start, end)
                
                # Smart Crop (9:16)
                print(f"DEBUG: Cropping...")
                cropped_clip = self._smart_crop(subclip)
                
                output_filename = os.path.join(output_dir, f"clip_{i+1}.mp4")
                print(f"DEBUG: Writing to {output_filename}...")
                # Fast encoding settings
                cropped_clip.write_videofile(
                    output_filename, 
                    codec='libx264', 
                    audio_codec='aac',
                    preset='ultrafast',  # Much faster encoding
                    bitrate='2000k',     # Lower bitrate = smaller files, faster
                    threads=4,           # Use multiple CPU cores
                    logger=None          # Disable progress bar for speed
                )
                print(f"DEBUG: Clip {i+1} written.")
                
                processed_files.append({
                    "path": output_filename,
                    "description": clip_meta['description'],
                    "score": clip_meta['viral_score']
                })
            except Exception as e:
                print(f"Error processing clip {i}: {e}")
        
        original_clip.close()
        return processed_files

    def _time_to_seconds(self, time_str):
        """Converts MM:SS to seconds."""
        m, s = map(int, time_str.split(':'))
        return m * 60 + s

    def _smart_crop(self, clip):
        """Crops a clip to 9:16 vertical format (center crop)."""
        w, h = clip.size
        # Target 9:16
        target_ratio = 9/16
        
        # Calculate new width for 9:16 aspect ratio relative to original height
        new_w = int(h * target_ratio)
        if new_w > w:
            new_w = w
            new_h = int(w / target_ratio)
        else:
            new_h = h

        # Center Crop
        x1 = (w - new_w) // 2
        x2 = x1 + new_w
        
        return clip.cropped(x1=x1, x2=x2)

    
class AudioEngine:
    def __init__(self):
        self.model = whisper.load_model("base")

    def transcribe(self, audio_path):
        """Transcribes audio using Whisper."""
        result = self.model.transcribe(audio_path)
        return result['text']

