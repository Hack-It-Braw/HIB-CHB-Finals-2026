import os
import uuid
import tempfile
import speech_recognition as sr
from typing import Optional
from fastapi import FastAPI, UploadFile, File, HTTPException, Request, Response, Cookie
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

app = FastAPI()

FLAG = os.environ.get("GZCTF_FLAG") or os.environ.get("FLAG") or "HIBCHB26{flag_not_configured}"

SESSIONS = {}

HONORIFIC_TOKENS = ["mbak", "yu", "nyuwun", "kulonuwun", "bu", "punteun", "dherek", "mugi"]
KASAR_TOKENS = ["cok", "jancok", "dancok", "asoo", "su", "ndasmu", "matamu", "koe", "koen", "raimu"]

FOOD_QUERY_TOKENS = ["dhaharan menopo", "panganan opo", "ana panganan opo", "wonten dhaharan menopo", "pilihan dhaharan", "menu dhaharan", "menu makanan"]
DRINK_QUERY_TOKENS = ["unjukan menopo", "ombenan opo", "ana ombenan opo", "wonten unjukan menopo", "pilihan unjukan", "menu unjukan", "menu minuman"]

SKIP_FOOD_TOKENS = ["boten usah dhaharan", "boten usah makan", "ora usah makan", "tanpa dhaharan", "tanpa makan", "boten usah panganan"]
SKIP_DRINK_TOKENS = ["boten usah unjukan", "boten usah minum", "ora usah minum", "tanpa unjukan", "tanpa minum", "boten usah ombenan"]

HEALTHY_FOOD_TOKENS = ["sega pecel", "sayur bening", "tahu kukus", "tempe bacem", "sega tiwul"]
UNHEALTHY_FOOD_TOKENS = ["gorengan", "mendoan", "jeroan", "gajih", "micin"]

HEALTHY_DRINK_TOKENS = ["es teh tawar", "teh tawar", "wedang jahe", "banyu putih", "tanpa gula", "banyu bening"]
UNHEALTHY_DRINK_TOKENS = ["es teh manis", "teh manis", "es teler", "es campur", "soda", "sirup"]

app.mount("/static", StaticFiles(directory="static"), name="static")

def reset_session(session_id: str):
    """Mereset status sesi pemain ke kondisi awal (Auto-Reset)."""
    SESSIONS[session_id] = {
        "food_ordered": False,
        "food_healthy": False,
        "drink_ordered": False,
        "drink_healthy": False
    }

def get_or_create_session(session_id: Optional[str]) -> tuple[str, dict]:
    if not session_id or session_id not in SESSIONS:
        new_id = str(uuid.uuid4())
        reset_session(new_id)
        return new_id, SESSIONS[new_id]
    return session_id, SESSIONS[session_id]

@app.get("/")
async def read_index():
    return FileResponse("static/index.html")

@app.post("/api/order")
async def process_order(request: Request, response: Response, file: UploadFile = File(...), session_id: Optional[str] = Cookie(None)):
    if not file.filename.endswith('.wav'):
        raise HTTPException(status_code=400, detail="Mung file .wav ingkang dipun parengaken.")

    sid, session = get_or_create_session(session_id)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    recognizer = sr.Recognizer()
    transcript = ""

    try:
        with sr.AudioFile(tmp_path) as source:
            audio = recognizer.record(source)
            transcript = recognizer.recognize_google(audio, language="jv-ID").lower()
    except sr.UnknownValueError:
        os.remove(tmp_path)
        res = JSONResponse({
            "transcript": "...",
            "session_state": session,
            "message": "Mbok Yu Sum: 'Pangapunten, Mbok Yu boten mireng pesenan panjenengan. Cobi ngendika ingkang cetha maneh!'"
        })
        res.set_cookie(key="session_id", value=sid)
        return res
    except Exception:
        os.remove(tmp_path)
        res = JSONResponse({
            "transcript": "...",
            "session_state": session,
            "message": "Mbok Yu Sum: 'Sistem ngalami gangguan audio!'"
        })
        res.set_cookie(key="session_id", value=sid)
        return res

    os.remove(tmp_path)

    if any(token in transcript for token in KASAR_TOKENS):
        reset_session(sid)
        res = JSONResponse({
            "transcript": transcript,
            "session_state": SESSIONS[sid],
            "message": "Mbok Yu Sum: 'Hush! Ojo ngomong kasar ngono, boten wonten tata krama babar blas! Pesenan dipun batalaken, cobi saking awal!'"
        })
        res.set_cookie(key="session_id", value=sid)
        return res

    if not any(token in transcript for token in HONORIFIC_TOKENS):
        reset_session(sid)
        res = JSONResponse({
            "transcript": transcript,
            "session_state": SESSIONS[sid],
            "message": "Mbok Yu Sum: 'Wong Jowo punika kedah gadhah unggah-ungguh! Sapa Mbok Yu dhisik nganggé basa ingkang sopan... Pesenan dipun batalaken, cobi saking awal.'"
        })
        res.set_cookie(key="session_id", value=sid)
        return res

    if any(token in transcript for token in FOOD_QUERY_TOKENS):
        res = JSONResponse({
            "transcript": transcript,
            "session_state": session,
            "message": "Mbok Yu Sum: 'Dhaharan ingkang wonten inggih punika sega pecel, gorengan mendoan, sayur bening, lan jeroan.'"
        })
        res.set_cookie(key="session_id", value=sid)
        return res

    if any(token in transcript for token in DRINK_QUERY_TOKENS):
        res = JSONResponse({
            "transcript": transcript,
            "session_state": session,
            "message": "Mbok Yu Sum: 'Unjukan ingkang wonten inggih punika es teh, wedang jahe, es teler, lan banyu putih.'"
        })
        res.set_cookie(key="session_id", value=sid)
        return res

    has_unhealthy_food = any(token in transcript for token in UNHEALTHY_FOOD_TOKENS)
    has_unhealthy_drink = any(token in transcript for token in UNHEALTHY_DRINK_TOKENS)

    if has_unhealthy_food or has_unhealthy_drink:
        reset_session(sid)
        res = JSONResponse({
            "transcript": transcript,
            "session_state": SESSIONS[sid],
            "message": "Mbok Yu Sum: 'Walah, wonten ingkang boten sehat dipun pesen! Kolesterol utawi gula panjenengan saged minggah. Pesenan tak batalaken kabeh, cobi dipun baleni saking awal!'"
        })
        res.set_cookie(key="session_id", value=sid)
        return res

    if any(token in transcript for token in HEALTHY_FOOD_TOKENS):
        session["food_ordered"] = True
        session["food_healthy"] = True
    elif any(token in transcript for token in SKIP_FOOD_TOKENS):
        session["food_ordered"] = True
        session["food_healthy"] = False

    if any(token in transcript for token in HEALTHY_DRINK_TOKENS):
        session["drink_ordered"] = True
        session["drink_healthy"] = True
    elif any(token in transcript for token in SKIP_DRINK_TOKENS):
        session["drink_ordered"] = True
        session["drink_healthy"] = False

    if session["food_ordered"] and session["drink_ordered"]:
        if session["food_healthy"] and session["drink_healthy"]:
            msg = f"Mbok Yu Sum: 'Nggih mas/mbak, pinter sanget pesen dhaharan lan unjukan ingkang sehat sadaya! Iki ganjaranipun: {FLAG}'"
            reset_session(sid)
        else:
            msg = "Mbok Yu Sum: 'Pesenan sampun jangkep, nanging wonten ingkang dipun lewati utawi boten sehat. Boten pikantuk ganjaran! Pesenan dipun batalaken, cobi saking awal.'"
            reset_session(sid)
    elif session["food_ordered"] and not session["drink_ordered"]:
        msg = "Mbok Yu Sum: 'Sampun dipun catet dhaharanipun. Sampeyan badhe ngunjuk menopo? (Utawi ngendika \"boten usah unjukan\")'"
    elif session["drink_ordered"] and not session["food_ordered"]:
        msg = "Mbok Yu Sum: 'Sampun dipun catet unjukanipun. Sampeyan badhe dhahar menopo? (Utawi ngendika \"boten usah dhaharan\")'"
    else:
        msg = "Mbok Yu Sum: 'Pesenanipun panjenengan kirang cetha. Badhe pesan dhaharan utawi unjukan menopo?'"

    res = JSONResponse({
        "transcript": transcript,
        "session_state": session,
        "message": msg
    })
    res.set_cookie(key="session_id", value=sid)
    return res

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)