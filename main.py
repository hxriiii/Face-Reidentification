import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
import cv2
import yt_dlp
import uuid
import shutil
import numpy as np
from deepface import DeepFace
from sklearn.cluster import DBSCAN
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

class VideoRequest(BaseModel):
    url: str

def download_video(url: str, output_path: str):
    ydl_opts = {
        'format': 'worst[ext=mp4]/best', # Fast download prioritizing mp4
        'outtmpl': output_path,
        'quiet': True,
        'no_warnings': True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

def extract_faces(video_path: str, output_dir: str, max_faces=20):
    cap = cv2.VideoCapture(video_path)
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    fps = fps if fps > 0 else 30
    frame_skip = int(fps * 1.5) # Check every 1.5 seconds
    
    frame_count = 0
    all_faces_data = [] # Stores dicts with embeddings and image info
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        if frame_count % frame_skip == 0:
            try:
                # Use DeepFace to detect (RetinaFace) and embed (ArcFace)
                objs = DeepFace.represent(
                    img_path=frame, 
                    model_name="ArcFace", 
                    detector_backend="retinaface", 
                    enforce_detection=True
                )
                
                # Format MM:SS
                timestamp_secs = frame_count // fps
                timestamp_str = f"{int(timestamp_secs//60):02d}:{int(timestamp_secs%60):02d}"

                for obj in objs:
                    area = obj["facial_area"]
                    x, y, w, h_box = area["x"], area["y"], area["w"], area["h"]
                    
                    # Add padding to box for the final saved image
                    pad_x = int(w * 0.3)
                    pad_y = int(h_box * 0.4)
                    x1 = max(0, x - pad_x)
                    y1 = max(0, y - int(pad_y * 1.5)) # more padding on top for head
                    x2 = min(frame.shape[1], x + w + pad_x)
                    y2 = min(frame.shape[0], y + h_box + pad_y)
                    
                    face_img = frame[y1:y2, x1:x2]
                    if face_img.size == 0:
                        continue
                        
                    all_faces_data.append({
                        "embedding": obj["embedding"],
                        "face_img": face_img,
                        "timestamp": timestamp_str
                    })
            except ValueError:
                # No face detected in this frame
                pass
                
        frame_count += 1
             
    cap.release()
    
    if len(all_faces_data) == 0:
        return []
        
    # Step 4: Clustering (the magic 🔥)
    # Convert list of embeddings to numpy array
    embeddings = np.array([f["embedding"] for f in all_faces_data])
    
    # Use DBSCAN to cluster identical faces. 
    # ArcFace uses cosine distance efficiently.
    clustering = DBSCAN(eps=0.45, min_samples=2, metric="cosine").fit(embeddings)
    labels = clustering.labels_
    
    unique_labels = set(labels)
    face_urls = []
    
    # For handling edge case where we only have a few faces that were seen only once
    # and they all get marked as noise (-1). We might want to fallback to min_samples=1
    # if everything is considered noise.
    if all(l == -1 for l in unique_labels) and len(all_faces_data) > 0:
         clustering = DBSCAN(eps=0.45, min_samples=1, metric="cosine").fit(embeddings)
         labels = clustering.labels_
         unique_labels = set(labels)

    for label in unique_labels:
        if label == -1: # Skip noisy unclustered single frames
            continue
            
        cluster_indices = np.where(labels == label)[0]
        
        occurrences = []
        best_face_url = ""
        
        for idx in cluster_indices:
            face_info = all_faces_data[idx]
            filename = f"face_{uuid.uuid4().hex[:8]}.jpg"
            filepath = os.path.join(output_dir, filename)
            cv2.imwrite(filepath, face_info["face_img"])
            
            url = f"http://localhost:8000/static/{filename}"
            if best_face_url == "":
                best_face_url = url
                
            occurrences.append({"image": url, "timestamp": face_info["timestamp"]})
            
        face_urls.append({
            "id": str(uuid.uuid4()),
            "image": best_face_url,
            "timestamp": occurrences[0]["timestamp"],
            "occurrences": occurrences
        })
        
        if len(face_urls) >= max_faces:
             break
             
    return face_urls

@app.post("/process")
async def process_video(req: VideoRequest):
    video_path = f"target_{uuid.uuid4().hex[:8]}.mp4"
    try:
        download_video(req.url, video_path)
        faces = extract_faces(video_path, "static", max_faces=20)
        return {"success": True, "faces": faces}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        if os.path.exists(video_path):
            try:
                os.remove(video_path)
            except:
                pass
