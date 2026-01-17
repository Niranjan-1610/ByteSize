# 🚀 PulsePoint AI - Multimodal Video Transformation

Transform long-form videos into **viral vertical reels** (9:16) in seconds using AI-powered content analysis.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

- **YouTube Integration** - Paste any YouTube URL to process
- **Video Upload** - Support for MP4, MOV, AVI files
- **AI Analysis** - Uses Google Gemini 1.5 Flash to identify viral-worthy moments
- **Smart Cropping** - Auto-converts horizontal videos to vertical 9:16 format
- **Instant Download** - Download processed clips with one click

## 🖥️ Demo

The app provides a clean, modern interface:
1. Upload a video or paste a YouTube URL
2. Click "Start Processing"
3. Get vertical reels ready for TikTok, Instagram, or YouTube Shorts

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **AI**: Google Gemini 1.5 Flash
- **Video Processing**: MoviePy
- **YouTube Download**: yt-dlp

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/pulsepoint-ai.git
   cd pulsepoint-ai
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   # Create .env file
   echo "GEMINI_API_KEY=your_api_key_here" > .env
   ```
   Get your API key from [Google AI Studio](https://aistudio.google.com/)

4. **Run the app locally**
   ```bash
   python -m streamlit run app.py --server.port 8502
   ```

## 🌐 Deployment (Public Link)

To get a public link that anyone can access:

1. **Upload to GitHub**: Push your code to a public GitHub repository.
2. **Streamlit Community Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io/).
   - Connect your GitHub account.
   - Select your `pulsepoint-ai` repository and `app.py` as the main file.
3. **Add Secrets**:
   - In the Streamlit app settings, go to **Secrets**.
   - Add your Gemini key:
     ```toml
     GEMINI_API_KEY = "your_api_key_here"
     ```
4. **Deploy**: Click "Deploy" and you'll get a URL like `https://pulsepoint-ai.streamlit.app`.


## 📁 Project Structure

```
pulsepoint-ai/
├── app.py              # Main Streamlit application
├── processor.py        # Video processing & AI analysis
├── utils.py            # Utility functions
├── requirements.txt    # Python dependencies
├── .env                # API keys (not tracked)
└── README.md           # Documentation
```

## 🔑 Environment Variables

| Variable | Description |
|----------|-------------|
| `GEMINI_API_KEY` | Your Google Gemini API key |

## 📄 Requirements

```
streamlit
google-generativeai
moviepy
yt-dlp
python-dotenv
opencv-python
```

## 🚀 Usage

1. Open the app at `http://localhost:8501`
2. Either:
   - Upload a video file (MP4, MOV, AVI)
   - Paste a YouTube URL
3. Click **"Start Processing"**
4. Wait for clips to generate
5. Download your viral reels!

## ⚠️ Notes

- Videos are automatically cropped to 9:16 vertical format
- For best results, use videos 5+ minutes long
- Processing time depends on video length

## 📝 License

MIT License - feel free to use for personal or commercial projects.

## 🤝 Contributing

Pull requests welcome! For major changes, open an issue first.

---

Built with ❤️ for the Hackathon
