from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import numpy as np
import os
import whisper
import tempfile
import soundfile as sf
from typing import List, Optional

# Import local AI components
from agent.agent import chat_with_langchain_agent
from agent.firebase_config import initialize_firebase, get_data, set_data, update_data, push_data, delete_data

# Initialize FastAPI app
app = FastAPI(
    title="Smart Home Agent API",
    description="AI-powered smart home control with voice and text input",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define the audio recognition model
whisper_model_name = os.environ.get("AUDIO_MODEL", "base")

# Load the speech recognition model
whisper_model = None
try:
    whisper_model = whisper.load_model(whisper_model_name)
    print(f"Whisper model '{whisper_model_name}' loaded successfully.")
except Exception as e:
    print(f"Error loading Whisper model: {e}")

# Initialize Firebase
try:
    initialize_firebase()
    print("Firebase Realtime Database connected successfully.")
except Exception as e:
    print(f"Warning: Firebase initialization failed: {e}")

# Pydantic models for request/response
class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class TextRequest(BaseModel):
    message: str
    history: Optional[List[List[Optional[str]]]] = []

class TextResponse(BaseModel):
    history: List[List[Optional[str]]]
    latest_response: str

class AudioResponse(BaseModel):
    transcribed_text: Optional[str] = None
    history: List[List[Optional[str]]]
    latest_response: str
    error: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    whisper_model: str
    whisper_loaded: bool

class FirebaseGetRequest(BaseModel):
    path: str = "/"

class FirebaseSetRequest(BaseModel):
    path: str
    data: dict | list | str | int | float | bool

class FirebaseUpdateRequest(BaseModel):
    path: str
    data: dict

class FirebasePushRequest(BaseModel):
    path: str
    data: dict | list | str | int | float | bool

class FirebaseDeleteRequest(BaseModel):
    path: str

class FirebaseResponse(BaseModel):
    success: bool
    data: Optional[dict | list | str | int | float | bool] = None
    message: Optional[str] = None
    key: Optional[str] = None

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Smart Home Agent API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "text": "/api/text",
            "audio": "/api/audio",
            "firebase": {
                "get": "/api/firebase/get",
                "set": "/api/firebase/set",
                "update": "/api/firebase/update",
                "push": "/api/firebase/push",
                "delete": "/api/firebase/delete"
            }
        }
    }

# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        whisper_model=whisper_model_name,
        whisper_loaded=whisper_model is not None
    )

# Text processing endpoint
@app.post("/api/text", response_model=TextResponse)
async def process_text(request: TextRequest):
    """
    Processes text input and returns the conversation history with AI response.
    """
    try:
        # Process the message through the agent
        updated_history = chat_with_langchain_agent(
            message=request.message,
            history=request.history
        )

        # Get the latest response
        latest_response = updated_history[-1][1] if updated_history else ""

        return TextResponse(
            history=updated_history,
            latest_response=latest_response
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing text: {str(e)}")

# Audio processing endpoint
@app.post("/api/audio", response_model=AudioResponse)
async def process_audio(
    audio_file: UploadFile = File(...),
    history: str = "[]"  # JSON string of history
):
    """
    Processes audio input, transcribes it using Whisper, and returns AI response.
    Expects a WAV audio file.
    """
    import json

    # Parse history from JSON string
    try:
        chat_history = json.loads(history)
    except json.JSONDecodeError:
        chat_history = []

    # Check if Whisper model is loaded
    if whisper_model is None:
        error_msg = "Whisper model not loaded. Cannot transcribe audio."
        chat_history.append(["Error: Whisper model not loaded", None])
        chat_history[-1][1] = "I'm sorry, I cannot process audio at the moment. Please use the text input."
        return AudioResponse(
            history=chat_history,
            latest_response=chat_history[-1][1],
            error=error_msg
        )

    transcribed_text = ""

    try:
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
            content = await audio_file.read()
            tmp_file.write(content)
            temp_path = tmp_file.name

        # Load and process audio
        audio_data, sample_rate = sf.read(temp_path)

        # Ensure mono audio
        if audio_data.ndim > 1:
            audio_data = audio_data[:, 0]

        # Normalize audio to float32 in range [-1, 1]
        if audio_data.dtype == np.int16:
            audio_data = audio_data.astype(np.float32) / 32768.0
        elif audio_data.dtype == np.int32:
            audio_data = audio_data.astype(np.float32) / 2147483648.0
        elif audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)

        # Save normalized audio
        sf.write(temp_path, audio_data, sample_rate)

        # Transcribe with Whisper
        result = whisper_model.transcribe(temp_path, fp16=False)
        transcribed_text = result["text"].strip()

        # Clean up temp file
        os.unlink(temp_path)

        if not transcribed_text:
            error_msg = "No clear speech detected in audio."
            chat_history.append(["Audio input (no clear speech detected).", None])
            chat_history[-1][1] = "I couldn't understand what you said from the audio."
            return AudioResponse(
                history=chat_history,
                latest_response=chat_history[-1][1],
                error=error_msg
            )

        # Process transcribed text through agent
        chat_history = chat_with_langchain_agent(
            message=transcribed_text,
            history=chat_history
        )

        return AudioResponse(
            transcribed_text=transcribed_text,
            history=chat_history,
            latest_response=chat_history[-1][1]
        )

    except Exception as e:
        error_msg = f"Error processing audio: {str(e)}"
        chat_history.append([f"Transcription failed: {str(e)}", None])
        chat_history[-1][1] = "Cannot process the audio as transcription failed."

        # Clean up temp file if it exists
        try:
            if 'temp_path' in locals():
                os.unlink(temp_path)
        except:
            pass

        return AudioResponse(
            history=chat_history,
            latest_response=chat_history[-1][1],
            error=error_msg
        )

# Firebase Realtime Database endpoints
@app.post("/api/firebase/get", response_model=FirebaseResponse)
async def firebase_get(request: FirebaseGetRequest):
    """
    Get data from Firebase Realtime Database at the specified path.
    """
    try:
        data = get_data(request.path)
        return FirebaseResponse(
            success=True,
            data=data,
            message=f"Data retrieved from {request.path}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting data: {str(e)}")

@app.post("/api/firebase/set", response_model=FirebaseResponse)
async def firebase_set(request: FirebaseSetRequest):
    """
    Set data in Firebase Realtime Database at the specified path.
    This will overwrite existing data at the path.
    """
    try:
        set_data(request.path, request.data)
        return FirebaseResponse(
            success=True,
            message=f"Data set at {request.path}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error setting data: {str(e)}")

@app.post("/api/firebase/update", response_model=FirebaseResponse)
async def firebase_update(request: FirebaseUpdateRequest):
    """
    Update data in Firebase Realtime Database at the specified path.
    This will only update the specified fields, keeping other fields intact.
    """
    try:
        update_data(request.path, request.data)
        return FirebaseResponse(
            success=True,
            message=f"Data updated at {request.path}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating data: {str(e)}")

@app.post("/api/firebase/push", response_model=FirebaseResponse)
async def firebase_push(request: FirebasePushRequest):
    """
    Push new data to Firebase Realtime Database at the specified path.
    This creates a new child with an auto-generated key.
    """
    try:
        key = push_data(request.path, request.data)
        return FirebaseResponse(
            success=True,
            key=key,
            message=f"Data pushed to {request.path} with key {key}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error pushing data: {str(e)}")

@app.post("/api/firebase/delete", response_model=FirebaseResponse)
async def firebase_delete(request: FirebaseDeleteRequest):
    """
    Delete data from Firebase Realtime Database at the specified path.
    """
    try:
        delete_data(request.path)
        return FirebaseResponse(
            success=True,
            message=f"Data deleted at {request.path}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting data: {str(e)}")

# Run the application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)