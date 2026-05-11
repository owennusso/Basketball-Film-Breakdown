from fastapi import FastAPI, UploadFile, File
import cv2
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-2.5-flash"


def extract_frames(video_path, max_frames=10):
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frames = []

    if total_frames == 0:
        cap.release()
        return frames

    indices = [int(i * total_frames / max_frames) for i in range(max_frames)]

    for idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        success, frame = cap.read()
        if not success:
            continue
        _, buffer = cv2.imencode(".jpg", frame)
        frames.append(buffer.tobytes())

    cap.release()
    return frames


@app.get("/")
def home():
    return {"status": "working"}


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    temp_path = f"temp_{file.filename}"

    with open(temp_path, "wb") as f:
        f.write(await file.read())

    try:
        frames = extract_frames(temp_path)

        if not frames:
            return {"error": "no frames extracted"}

        contents: list = [
            """You are an expert basketball analyst. Analyze this single basketball play clip and provide a detailed but concise scouting report.

Focus on:

OFFENSE:
- On-ball actions (drives, screens, ball handling, passing decisions)
- Off-ball movement (cuts, spacing, positioning)
- Play type (pick-and-roll, isolation, off-ball screen, etc.)
- Execution quality

DEFENSE:
- Coverage scheme (drop, hedge, switch, man, zone)
- On-ball defense
- Off-ball awareness and rotations
- Breakdowns or lapses

PLAYERS:
- Call out specific jersey numbers
- Note individual decisions, both good and bad
- Highlight any standout actions

Keep it sharp and specific to exactly what happens in this clip. No filler. Lead with the play type, then break down each side."""
        ]

        for frame in frames:
            contents.append(
                types.Part(
                    inline_data=types.Blob(data=frame, mime_type="image/jpeg")
                )
            )

        response = client.models.generate_content(
            model=MODEL,
            contents=contents
        )

        return {
            "filename": file.filename,
            "frames_extracted": len(frames),
            "analysis": response.text
        }

    except Exception as e:
        return {
            "error": str(e),
            "status": "analysis failed"
        }

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)