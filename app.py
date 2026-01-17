import streamlit as st
import os
import time
from utils import configure_gemini, save_uploaded_file, cleanup_temp_files, create_temp_dir, remove_temp_dir, download_youtube_video, zip_files
from processor import GeminiProcessor, VideoEngine, AudioEngine
from moviepy import VideoFileClip

# Page Config
st.set_page_config(
    page_title="PulsePoint AI",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for "Ultra-Modern" look
st.markdown("""
<style>
    .reportview-container {
        background: #0E1117;
    }
    .main {
        background: #0E1117;
    }
    h1, h2, h3 {
        color: #FAFAFA;
        font-family: 'Inter', sans-serif;
    }
    .stButton>button {
        background: linear-gradient(90deg, #FF4B4B 0%, #FF9056 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(255, 75, 75, 0.3);
    }
    .css-1d391kg {
        background-color: #1F2937;
        border-radius: 12px;
        padding: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Main Content
st.title("🚀 Multimodal Video Transformation")
st.markdown("Transform long-form content into **viral shorts** in seconds.")

uploaded_file = st.file_uploader("Upload Video", type=['mp4', 'mov', 'avi'])
youtube_url = st.text_input("Or paste a YouTube URL")

if st.button("start processing", type="primary"):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        st.error("Please configure GEMINI_API_KEY in .env file.")
    elif not uploaded_file and not youtube_url:
        st.error("Please upload a video file or enter a YouTube URL.")
    else:
        # Processing Logic
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # 1. Setup
            status_text.text("Initializing environment...")
            temp_dir = create_temp_dir()
            
            if uploaded_file:
                video_path = save_uploaded_file(uploaded_file)
            else:
                status_text.text("📥 Downloading YouTube video (this may take a moment)...")
                video_path = download_youtube_video(youtube_url, temp_dir)
                if not video_path:
                    st.error("Failed to download YouTube video.")
                    st.stop()
            
            progress_bar.progress(10)
            
            # Get video duration for smart fallback
            video_clip_temp = VideoFileClip(video_path)
            video_duration = int(video_clip_temp.duration)
            video_clip_temp.close()
            
            # 2. AI Analysis
            status_text.text("🤖 Analyzing video content (finding viral moments)...")
            gemini = GeminiProcessor(api_key)
            clips_data = gemini.analyze_video(video_path)
            
            if not clips_data:
                # Smart fallback: Generate clips based on video duration
                st.warning("AI analysis unavailable. Using automatic clip generation...")
                clip_duration = min(30, video_duration)  # 30 seconds per clip
                num_clips = min(5, max(1, video_duration // clip_duration))  # 5 clips as requested
                
                clips_data = []
                for i in range(num_clips):
                    start_sec = i * clip_duration
                    end_sec = min(start_sec + clip_duration, video_duration)
                    start_min, start_s = divmod(start_sec, 60)
                    end_min, end_s = divmod(end_sec, 60)
                    clips_data.append({
                        "start_timestamp": f"{start_min:02d}:{start_s:02d}",
                        "end_timestamp": f"{end_min:02d}:{end_s:02d}",
                        "description": f"Clip {i+1}",
                        "viral_score": 7
                    })
                
            st.success(f"Generating {len(clips_data)} viral clips!")
            progress_bar.progress(40)
            
            # 3. Processing (Cutting & Smart Cropping)
            status_text.text("✂️ Cutting and Smart Cropping (9:16)...")
            video_engine = VideoEngine()
            processed_clips = video_engine.process_clips(video_path, clips_data, temp_dir)
            progress_bar.progress(90)
            
            # Skip transcription (requires FFmpeg)
            final_results = processed_clips
            for clip in final_results:
                clip['transcript'] = "Transcription disabled"
            
            progress_bar.progress(100)
            status_text.text("✅ Processing Complete!")
            
            # 5. Display Results
            st.divider()
            
            # Batch Download Section
            st.subheader("🔥 Viral Output")
            clip_paths = [r['path'] for r in final_results]
            zip_path = os.path.join(temp_dir, "all_reels.zip")
            if zip_files(clip_paths, zip_path):
                with open(zip_path, "rb") as zf:
                    st.download_button(
                        label="📦 Download All Reels (.zip)",
                        data=zf,
                        file_name="all_viral_reels.zip",
                        mime="application/zip",
                        use_container_width=True
                    )
            
            st.write("") # Spacer
            
            cols = st.columns(3)
            for i, result in enumerate(final_results):
                with cols[i % 3]:
                    st.video(result['path'])
                    st.markdown(f"**Score:** {result['score']}/10")
                    st.caption(result['description'])
                    
                    # Download Button
                    with open(result['path'], "rb") as file:
                        btn = st.download_button(
                            label="⬇️ Download Reel",
                            data=file,
                            file_name=f"viral_clip_{i+1}.mp4",
                            mime="video/mp4"
                        )
            
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            st.exception(e)
        finally:
            # Cleanup
            if 'video_path' in locals() and video_path:
                os.remove(video_path)
            # We don't remove temp_dir immediately so user can download, 
            # but in a real app we'd handle this better. 
            # For hackathon, maybe keep it until session restart?
            # Or just rely on OS temp cleanup.
