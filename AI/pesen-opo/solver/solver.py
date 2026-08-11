import os
import requests
from gtts import gTTS
from pydub import AudioSegment

TARGET_URL = "http://localhost:5000/api/order"

def generate_wav(text: str, output_wav: str):
    """Synthesizes Javanese text to speech and converts MP3 to WAV format."""
    mp3_file = f"{output_wav}.mp3"
    tts = gTTS(text=text, lang='jw')
    tts.save(mp3_file)
    
    sound = AudioSegment.from_mp3(mp3_file)
    sound.export(output_wav, format="wav")
    
    if os.path.exists(mp3_file):
        os.remove(mp3_file)

def main():
    session = requests.Session()

    food_wav = "order_food.wav"
    drink_wav = "order_drink.wav"

    try:
        print("[+] Step 1: Generating healthy food order audio...")
        generate_wav("mbak nyuwun sega pecel", food_wav)

        print("[+] Sending food order to server...")
        with open(food_wav, "rb") as f:
            res1 = session.post(TARGET_URL, files={"file": (food_wav, f, "audio/wav")})
        
        json_res1 = res1.json()
        print(f"[>] Server Response 1: {json_res1.get('message')}\n")

        print("[+] Step 2: Generating healthy drink order audio...")
        generate_wav("mbak nyuwun es teh tawar", drink_wav)

        print("[+] Sending drink order to server...")
        with open(drink_wav, "rb") as f:
            res2 = session.post(TARGET_URL, files={"file": (drink_wav, f, "audio/wav")})

        json_res2 = res2.json()
        print(f"[>] Server Response 2: {json_res2.get('message')}\n")

    finally:
        for wav_file in [food_wav, drink_wav]:
            if os.path.exists(wav_file):
                os.remove(wav_file)

if __name__ == "__main__":
    main()