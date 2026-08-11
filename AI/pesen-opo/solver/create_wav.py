from gtts import gTTS
from pydub import AudioSegment
import os

text = "Mbak, nyuwun es teh tawar"
filename = "pesanan"

tts = gTTS(text=text, lang='jw')
tts.save(f"{filename}.mp3")

sound = AudioSegment.from_mp3(f"{filename}.mp3")
sound = sound.set_frame_rate(16000).set_channels(1)
sound.export(f"{filename}.wav", format="wav")

os.remove(f"{filename}.mp3")

print(f"File {filename}.wav has been created!")