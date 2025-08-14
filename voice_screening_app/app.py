# app_ios_uyumlu.py
import streamlit as st
import numpy as np
import librosa
import soundfile as sf
import tempfile, os, io, uuid, json
import parselmouth
from parselmouth.praat import call
from datetime import datetime

st.set_page_config(page_title="Ses Patolojisi Ön Tarama", layout="centered")
st.title("🎙️ Ses Patolojisi Ön Tarama (iOS/Web Uyumlu)")

TARGET_SR = 16000

# -------- Helpers --------
def save_temp_wav(uploaded_file):
    uploaded_file.seek(0)
    y, sr = librosa.load(uploaded_file, sr=TARGET_SR, mono=True)
    if np.max(np.abs(y)) > 0:
        y = y / np.max(np.abs(y)) * 0.95
    tmp_dir = tempfile.mkdtemp()
    wav_path = os.path.join(tmp_dir, f"{uuid.uuid4().hex}.wav")
    sf.write(wav_path, y, TARGET_SR)
    return wav_path, y, sr

def praat_metrics(wav_path):
    snd = parselmouth.Sound(wav_path)
    try:
        pitch = call(snd, "To Pitch", 0.0, 75, 600)
        mean_f0 = call(pitch, "Get mean", 0, 0, "Hertz")
        stdev_f0 = call(pitch, "Get standard deviation", 0, 0, "Hertz")
    except:
        mean_f0 = stdev_f0 = None
    try:
        pp = call(snd, "To PointProcess (periodic, cc)", 75, 600)
        jitter = call([snd, pp], "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3) * 100
        shimmer = call([snd, pp], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3) * 100
    except:
        jitter = shimmer = None
    return {"F0_mean_Hz": mean_f0, "F0_sd_Hz": stdev_f0,
            "Jitter_local_percent": jitter, "Shimmer_local_percent": shimmer}

# -------- Session --------
if "step" not in st.session_state: st.session_state.step = 1
if "anamnez" not in st.session_state: st.session_state.anamnez = {}
if "fonasyon" not in st.session_state: st.session_state.fonasyon = {}
if "artik" not in st.session_state: st.session_state.artik = {}

def go_next(): st.session_state.step = min(4, st.session_state.step+1)
def go_prev(): st.session_state.step = max(1, st.session_state.step-1)

# -------- Step 1: Anamnez --------
if st.session_state.step == 1:
    st.header("1) Anamnez")
    with st.form("anamnez_form"):
        name = st.text_input("Hasta adı")
        age = st.number_input("Yaş", min_value=0, max_value=120, value=30)
        sex = st.selectbox("Cinsiyet", ["Belirtmek istemiyorum","Erkek","Kadın"])
        damak_yarigi = st.selectbox("Damak yarığı", ["Hayır","Evet"])
        dil_bagi = st.selectbox("Dil bağı", ["Hayır","Evet"])
        malokluzon = st.selectbox("Maloklüzyon", ["Hayır","Evet"])
        submit = st.form_submit_button("Kaydet ve İlerle")
    if submit:
        st.session_state.anamnez = {"name":name,"age":age,"sex":sex,
                                     "damak_yarigi":damak_yarigi=="Evet",
                                     "dil_bagi":dil_bagi=="Evet",
                                     "malokluzon":malokluzon=="Evet"}
        st.success("Anamnez kaydedildi.")
        go_next()

# -------- Step 2: Fonasyon --------
elif st.session_state.step == 2:
    st.header("2) Fonasyon Testleri")
    vowels = ["aaaa","iiii","uuu","eee"]
    for v in vowels:
        st.subheader(v)
        f = st.file_uploader(f"{v} dosya yükle", type=["wav","m4a","mp3"], key=f"fon_{v}")
        if f:
            st.audio(f)
            try:
                wav_path,y,sr = save_temp_wav(f)
                metrics = praat_metrics(wav_path)
                st.session_state.fonasyon[v] = metrics
                st.json(metrics)
            except Exception as e:
                st.error("Dosya işlenemedi.")
                st.exception(e)
    cols = st.columns(2)
    if cols[0].button("Geri"): go_prev()
    if cols[1].button("Sonraki"): go_next()

# -------- Step 3: Artikülasyon --------
elif st.session_state.step == 3:
    st.header("3) Artikülasyon Testleri")
    phrases = {
        "p5": "Papa patates pişir",
        "p6": "Teta tatlı tat",
        "p7": "Kaka keki kokla",
        "p8": "Sesi seve seve söylerim",
        "p9": "Rıza razı razı oldu",
        "p10":"Bir berber bir berbere gel"
    }
    for k, txt in phrases.items():
        st.subheader(f"{txt}")
        f = st.file_uploader(f"{k} dosya yükle", type=["wav","m4a","mp3"], key=f"art_{k}")
        if f:
            st.audio(f)
            try:
                wav_path,y,sr = save_temp_wav(f)
                metrics = praat_metrics(wav_path)
                st.session_state.artik[k] = {"text":txt,"metrics":metrics}
                st.json(metrics)
            except Exception as e:
                st.error("Dosya işlenemedi.")
                st.exception(e)
    cols = st.columns(2)
    if cols[0].button("Geri"): go_prev()
    if cols[1].button("Sonraki"): go_next()

# -------- Step 4: Sonuç --------
elif st.session_state.step == 4:
    st.header("4) Sonuçlar")
    st.subheader("Anamnez")
    st.json(st.session_state.anamnez)
    st.subheader("Fonasyon")
    for k,v in st.session_state.fonasyon.items(): st.write(k); st.json(v)
    st.subheader("Artikülasyon")
    for k,v in st.session_state.artik.items(): st.write(v["text"]); st.json(v["metrics"])
    if st.button("Yeni Başlangıç"):
        st.session_state.step=1
        st.session_state.anamnez={}
        st.session_state.fonasyon={}
        st.session_state.artik={}
        st.experimental_rerun()
