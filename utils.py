import os
import tempfile
from groq import Groq

def transcribe_audio(api_key, audio_file):
    client = Groq(api_key=api_key)
    
    # Extract the original file extension
    file_extension = os.path.splitext(audio_file.name)[-1]
    
    # Save the uploaded file correctly to disk
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_audio:
        temp_audio.write(audio_file.getbuffer())  # Using getbuffer() is safer for Streamlit binary uploads
        temp_audio_path = temp_audio.name
        
    try:
        # FIX: Pass the actual opened file object pointer, not the raw read bytes
        with open(temp_audio_path, "rb") as f:
            transcript = client.audio.transcriptions.create(
                file=(audio_file.name, f),
                model="whisper-large-v3"
            )
        return transcript
    finally:
        # Ensure the temporary file is deleted from disk memory
        if os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)

def generate_content(api_key, transcript, model, custom_prompt):
    client = Groq(api_key=api_key)
    prompt = f"{custom_prompt}\n\nTranscript: {transcript}"
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are an expert tech podcast producer and social media manager."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=1500, 
    )
    
    return response.choices[0].message.content