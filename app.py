import os
import base64
import cv2
from flask import Flask, render_template, request, jsonify
from groq import Groq
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Apni Groq API Key yahan paste karein
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY)

latest_evidence_summary = "No evidence uploaded yet."

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    global latest_evidence_summary
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    ext = file.filename.rsplit('.', 1)[1].lower()

    try:
        # 1. IMAGE EVIDENCE ANALYSIS (Short & Crisp)
        if ext in ['jpg', 'jpeg', 'png', 'webp']:
            base64_img = encode_image(filepath)
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "You are a forensic AI. Analyze this image in a VERY SHORT and CRISP format (max 6-8 bullet points total, no tables, no long paragraphs). Cover: 1) Key Clues, 2) Incident Summary (2 lines), 3) Short Timeline (3 steps)."},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_img}"}}
                        ]
                    }
                ],
                model="qwen/qwen3.8-27b",
            )
            analysis = chat_completion.choices[0].message.content

        # 2. AUDIO EVIDENCE ANALYSIS
        elif ext in ['mp3', 'wav', 'm4a', 'ogg']:
            with open(filepath, "rb") as audio_file:
                transcription = client.audio.transcriptions.create(
                    file=(file.filename, audio_file.read()),
                    model="whisper-large-v3",
                )
            transcript_text = transcription.text
            chat_completion = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "Give a very short forensic summary and 3-step timeline in crisp bullet points (under 80 words)."},
                    {"role": "user", "content": f"Audio Transcript: {transcript_text}"}
                ],
                model="openai/gpt-oss-120b",
            )
            analysis = f"Transcript: \"{transcript_text}\"\n\n{chat_completion.choices[0].message.content}"

        # 3. VIDEO EVIDENCE ANALYSIS
        elif ext in ['mp4', 'avi', 'mov']:
            cap = cv2.VideoCapture(filepath)
            ret, frame = cap.read()
            cap.release()
            if ret:
                frame_path = os.path.join(UPLOAD_FOLDER, "extracted_frame.jpg")
                cv2.imwrite(frame_path, frame)
                base64_img = encode_image(frame_path)
                chat_completion = client.chat.completions.create(
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": "Analyze this CCTV video frame in a VERY SHORT and CRISP format (max 6 bullet points total). Cover Key Clues and Short Timeline."},
                                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_img}"}}
                            ]
                        }
                    ],
                    model="qwen/qwen3.8-27b",
                )
                analysis = f"Video Frame Extracted via OpenCV:\n\n{chat_completion.choices[0].message.content}"
            else:
                return jsonify({'error': 'Could not read video file.'}), 400
        else:
            return jsonify({'error': 'Unsupported file type! Upload Image, Audio, or Video.'}), 400

        latest_evidence_summary = analysis
        return jsonify({'result': analysis})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/ask', methods=['POST'])
def ask_investigator():
    question = request.json.get('question', '')
    chat_completion = client.chat.completions.create(
        messages=[
            {"role": "system", "content": f"You are CrimeVision AI. Answer the detective's question in 2 to 3 short, direct sentences (under 50 words, no tables) based on this evidence:\n{latest_evidence_summary}"},
            {"role": "user", "content": question}
        ],
        model="openai/gpt-oss-120b",
    )
    return jsonify({'answer': chat_completion.choices[0].message.content})

if __name__ == '__main__':
    app.run(debug=True)