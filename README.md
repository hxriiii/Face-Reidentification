# Face Re-Identification System 👤🔍

A powerful, AI-driven web application that automatically extracts, detects, and clusters human faces from any YouTube video or video URL. Built with FastAPI and DeepFace, it provides a clean interface to identify unique individuals across video timestamps without duplicates.

## ✨ Features

- **Automated Video Downloading:** Uses `yt-dlp` to fetch and process videos efficiently.
- **State-of-the-Art Face Detection:** Utilizes **RetinaFace** for highly accurate face bounding box detection.
- **Deep Metric Learning:** Embeds faces using **ArcFace** to capture unique facial features.
- **Smart Face Clustering:** Applies **DBSCAN** clustering (using cosine distance) to group identical faces together and eliminate duplicate detections of the same person.
- **Timestamp Tracking:** Automatically tracks and displays exactly when each unique person appears in the video.
- **Modern REST API:** Built on **FastAPI** for blazing-fast, asynchronous backend performance.

## 🛠️ Tech Stack

- **Backend:** FastAPI, Python 3.10+
- **AI/ML:** DeepFace, OpenCV, scikit-learn, TensorFlow/Keras
- **Video Processing:** yt-dlp
- **Frontend:** Vanilla HTML/CSS/JS

## 🚀 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone <YOUR_GITHUB_REPO_URL>
   cd reid-project
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - On Windows: `.\venv\Scripts\activate`
   - On Mac/Linux: `source venv/bin/activate`

4. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Start the server:**
   ```bash
   # On Windows, you can just double-click start_server.bat
   # Or run manually:
   python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

6. **Open the app:**
   Navigate to `http://localhost:8000/index.html` in your browser.

## 🧠 How it Works (The Pipeline)

1. **Ingestion:** The user submits a video URL. The backend downloads it temporarily.
2. **Frame Sampling:** The video is sampled at a dynamic frame rate (e.g., every 1.5 seconds) to optimize processing speed.
3. **Detection & Embedding:** `DeepFace.represent()` is called to locate faces and convert them into mathematical embeddings.
4. **DBSCAN Clustering:** Instead of returning 500 images of the same person, `DBSCAN` groups the embeddings using cosine distance. Noise (false positives or single blurry frames) is filtered out.
5. **Presentation:** The frontend displays exactly one high-quality thumbnail per unique person, along with a list of timestamps indicating every time they appeared on screen.

