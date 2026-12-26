import requests
import pandas as pd
import streamlit as st
from datetime import date
from html import escape

API = "http://localhost:8000"

st.set_page_config(page_title="StressPet", page_icon="\U0001F431", layout="wide")


def squash(markup):
    """Remove line breaks and indentation so Streamlit's Markdown does not break our HTML."""
    return "".join(line.strip() for line in markup.splitlines())


# ---------------------------------------------------------------- styles
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600&family=Nunito:wght@400;600;700;800&display=swap');
:root { --ink:#4A3F5C; --soft:#756A88; --lav:#CDB4DB; --deep:#8E7CC3; --pink:#FFC8DD; --peach:#FFD6BA; --mint:#B5EAD7; }
.stApp, .stApp p, .stApp label, .stApp li, .stApp button, .stApp input { font-family: 'Nunito', 'Segoe UI', sans-serif !important; color: var(--ink); }
.stApp { background: linear-gradient(165deg, #FFF8F0 0%, #F7EEFB 52%, #FFF0F4 100%); }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1120px; padding-top: 1.2rem; padding-bottom: 3rem; }
.hero { display: flex; align-items: center; gap: 16px; background: linear-gradient(120deg, #E9DDF5 0%, #FFD9E6 55%, #FFE8D6 100%); border-radius: 30px; padding: 20px 26px; margin-bottom: 18px; box-shadow: 0 10px 28px rgba(142,124,195,.18); }
.hero-icon { font-size: 2.8rem; line-height: 1; }
.hero-title { font-family: 'Fredoka', sans-serif; font-size: 2.2rem; font-weight: 600; line-height: 1.1; }
.hero-sub { color: var(--soft); margin-top: 4px; }
.card-title { font-family: 'Fredoka', sans-serif; font-size: 1.3rem; font-weight: 600; margin-bottom: 8px; }
div[class*="st-key-card"] { background: #fff; border-radius: 24px; padding: 22px 24px; box-shadow: 0 8px 26px rgba(142,124,195,.14); margin-bottom: 16px; }
.stats { display: flex; gap: 10px; flex-wrap: wrap; margin: 8px 0 14px; }
.stat { flex: 1 1 110px; border-radius: 18px; padding: 10px 12px; text-align: center; }
.stat-icon { font-size: 1.5rem; line-height: 1.2; }
.stat-val { font-family: 'Fredoka', sans-serif; font-size: 1.45rem; font-weight: 600; }
.stat-lbl { font-size: .8rem; color: var(--soft); }
.stat-hint { font-size: .8rem; font-weight: 800; }
.pet-card { border-radius: 34px; padding: 18px 18px 22px; text-align: center; box-shadow: 0 12px 32px rgba(142,124,195,.2); margin-bottom: 14px; }
.pet-bg-low { background: linear-gradient(165deg, #DDF6EA 0%, #FFF8F0 100%); }
.pet-bg-medium { background: linear-gradient(165deg, #FFF1D0 0%, #FFF8F0 100%); }
.pet-bg-high { background: linear-gradient(165deg, #FFDDE0 0%, #F1E8FA 100%); }
.pet-stage { display: flex; justify-content: center; }
.pet-svg { width: 250px; max-width: 68%; height: auto; overflow: visible; }
.bubble { position: relative; display: inline-block; max-width: 440px; margin-top: 8px; padding: 12px 18px; border-radius: 20px; background: #fff; font-weight: 700; box-shadow: 0 4px 14px rgba(74,63,92,.10); }
.bubble:before { content: ""; position: absolute; top: -8px; left: 50%; margin-left: -8px; border-left: 8px solid transparent; border-right: 8px solid transparent; border-bottom: 8px solid #fff; }
.pet-name { margin-top: 10px; font-size: .9rem; color: var(--soft); font-weight: 700; }
.pred-top { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-bottom: 6px; }
.badge { display: inline-block; padding: 6px 18px; border-radius: 999px; font-family: 'Fredoka', sans-serif; font-size: 1.2rem; font-weight: 600; }
.badge-low { background: #CFF1E2; color: #1F7A55; }
.badge-medium { background: #FFE3A8; color: #8A5A00; }
.badge-high { background: #FFC9CE; color: #A03040; }
.pred-sub { color: var(--soft); font-size: .9rem; }
.bar-row { display: flex; align-items: center; gap: 10px; margin: 8px 0; }
.bar-label { width: 70px; font-weight: 700; font-size: .9rem; }
.bar-track { flex: 1; height: 12px; border-radius: 999px; background: #EFE7F7; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 999px; transition: width .6s ease; }
.bar-val { width: 64px; text-align: right; font-size: .85rem; color: var(--soft); }
.tip { background: #fff; border-radius: 18px; padding: 12px 16px; margin-bottom: 10px; border-left: 6px solid var(--lav); box-shadow: 0 4px 14px rgba(142,124,195,.10); }
.tip-low { border-left-color: #7CCBA5; }
.tip-medium { border-left-color: #F5B85A; }
.tip-high { border-left-color: #F28B96; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 6px; }
.chip { width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: .75rem; font-weight: 800; color: #fff; }
.chip-low { background: #6FBF98; }
.chip-medium { background: #E9A63F; }
.chip-high { background: #E97C88; }
.chip-none { background: #CFC6DC; }
.legend { color: var(--soft); font-size: .85rem; }
.disclaimer { text-align: center; color: var(--soft); font-size: .85rem; margin-top: 10px; }
.stButton button { border-radius: 999px; border: none; padding: .55rem 1.4rem; font-weight: 800; background: #F1E8FA; color: var(--ink); transition: transform .15s ease, box-shadow .15s ease, background .2s ease; }
.stButton button:hover { transform: translateY(-2px); box-shadow: 0 6px 16px rgba(142,124,195,.25); background: #E7D9F5; color: var(--ink); }
.stButton button[data-testid="stBaseButton-primary"] { background: linear-gradient(120deg, #CDB4DB, #FFC8DD); }
.stButton button:focus-visible { outline: 3px solid var(--deep); outline-offset: 2px; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] { border-radius: 999px; padding: 8px 22px; background: #F1E8FA; }
.stTabs [aria-selected="true"] { background: linear-gradient(120deg, #CDB4DB, #FFC8DD); font-weight: 800; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
.stRadio [role="radiogroup"] { gap: 10px; flex-wrap: wrap; }
@keyframes bounce { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-12px); } }
@keyframes sway { 0%,100% { transform: rotate(-2.5deg); } 50% { transform: rotate(2.5deg); } }
@keyframes breathe { 0%,100% { transform: scale(1,1); } 50% { transform: scale(1.015,.985); } }
@keyframes blink { 0%,92%,100% { transform: scaleY(1); } 95% { transform: scaleY(.1); } }
@keyframes wag { 0%,100% { transform: rotate(-14deg); } 50% { transform: rotate(14deg); } }
@keyframes twinkle { 0%,100% { opacity: .25; transform: scale(.7); } 50% { opacity: 1; transform: scale(1.15); } }
@keyframes tear { 0% { transform: translateY(0); opacity: 0; } 15% { opacity: .95; } 85% { opacity: .8; } 100% { transform: translateY(24px); opacity: 0; } }
@keyframes pop { 0% { transform: scale(.7); } 60% { transform: scale(1.1); } 100% { transform: scale(1); } }
.body-anim { transform-box: fill-box; transform-origin: center bottom; }
.pet-low .body-anim { animation: bounce .9s ease-in-out infinite; }
.pet-medium .body-anim { animation: sway 5s ease-in-out infinite; }
.pet-high .body-anim { animation: breathe 6s ease-in-out infinite; }
.blink { transform-box: fill-box; transform-origin: center; animation: blink 4s infinite; }
.pet-medium .blink { animation-duration: 6s; }
.pet-high .blink { animation-duration: 9s; }
.tail { transform-box: fill-box; transform-origin: left center; }
.tail-low { animation: wag .6s ease-in-out infinite; }
.tail-medium { animation: wag 3.5s ease-in-out infinite; }
.twinkle { transform-box: fill-box; transform-origin: center; animation: twinkle 2s ease-in-out infinite; }
.tear { animation: tear 3.5s ease-in infinite; }
.pet-stage.pop .pet-svg { animation: pop .55s ease-out; }
@media (max-width: 640px) { .hero { padding: 16px; } .hero-title { font-size: 1.7rem; } .pet-svg { width: 210px; } div[class*="st-key-card"] { padding: 16px; } .bar-label { width: 58px; } }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
</style>
"""
st.markdown(squash(CSS), unsafe_allow_html=True)

# ---------------------------------------------------------------- content
LEVELS = {
    "low": {"label": "Low", "mood": "happy", "bar": "#7CCBA5", "bg": "#CFF1E2"},
    "medium": {"label": "Medium", "mood": "a little tired", "bar": "#F5B85A", "bg": "#FFE3A8"},
    "high": {"label": "High", "mood": "sad and tired", "bar": "#F28B96", "bg": "#FFC9CE"},
}
BUBBLES = {
    "low": "I'm so happy today! Your habits look steady. Keep shining!",
    "medium": "Hmm, I feel a little tired. A short break and an early night would help us both.",
    "high": "I'm here for you. Let's take a little break.",
}
SAVE_REACTIONS = {
    "low": "Yay, thanks for checking in! You're doing great!",
    "medium": "Thanks for telling me. Let's keep an eye on your rest today.",
    "high": "Thank you for sharing. I'm here for you. Let's take a little break.",
}
ACTIONS = {
    "hug": {
        "low": "Aww, thank you! Hugs make me even happier!",
        "medium": "That felt nice. I needed that.",
        "high": "Thank you... that really helps. I feel a little better.",
    },
    "play": {
        "low": "Yay, let's play! Catch me if you can!",
        "medium": "A little play sounds good. Just a few minutes!",
        "high": "Maybe something gentle today? Let's just sit together.",
    },
    "break": {
        "low": "Quick stretch time! Reach up high... and relax.",
        "medium": "Let's pause: breathe in for 4, out for 6. Do it three times.",
        "high": "Let's rest together. Breathe in for 4... out for 6. Repeat 5 times. You're doing great.",
    },
}
EXTRA_TIPS = {
    "low": [],
    "medium": ["Try a 5-minute stretch or a short walk before your next study block."],
    "high": [
        "Take a mini break now: breathe in for 4 seconds, out for 6, and repeat 5 times.",
        "Pick just one small task for the next hour and leave the rest for later.",
    ],
}
MOODS = {
    1: "\U0001F622 Rough",
    2: "\U0001F615 Low",
    3: "\U0001F610 Okay",
    4: "\U0001F642 Good",
    5: "\U0001F604 Great",
}
GOOD, OKAY, BAD = "#CFF1E2", "#FFE3C7", "#FFD3D8"


# ---------------------------------------------------------------- helpers
def normalize_level(level):
    """Turn the backend's stress_level text into 'low', 'medium' or 'high'."""
    text = str(level).strip().lower()
    if text.startswith("low"):
        return "low"
    if text.startswith("high"):
        return "high"
    return "medium"


def call_api(method, path, **kwargs):
    """Call the StressPet API. Shows a friendly message if the server is not reachable."""
    try:
        return requests.request(method, API + path, timeout=10, **kwargs)
    except requests.exceptions.ConnectionError:
        st.error("Can't reach the StressPet server. Start it with: uvicorn main:app --reload")
    except requests.exceptions.Timeout:
        st.error("The server took too long to answer. Please try again.")
    return None


def prob_value(probs, level):
    for name, value in probs.items():
        if normalize_level(name) == level:
            return float(value)
    return 0.0


def tone(kind, value):
    """Return (background colour, hint text) for a habit value."""
    if kind == "sleep":
        return (GOOD, "Well rested") if value >= 7 else ((OKAY, "Almost there") if value >= 6 else (BAD, "Needs rest"))
    if kind == "study":
        return (GOOD, "Balanced") if value < 6 else ((OKAY, "Busy day") if value < 8 else (BAD, "Long day"))
    if kind == "screen":
        return (GOOD, "Light") if value < 6 else ((OKAY, "Heavy") if value < 9 else (BAD, "Very high"))
    return (GOOD, "Bright") if value >= 4 else ((OKAY, "Okay") if value >= 3 else (BAD, "Low"))


def stat_card(icon, label, value, kind):
    bg, hint = tone(kind, value)
    return (
        f'<div class="stat" style="background:{bg}">'
        f'<div class="stat-icon">{icon}</div>'
        f'<div class="stat-val">{value:g}</div>'
        f'<div class="stat-lbl">{label}</div>'
        f'<div class="stat-hint">{hint}</div></div>'
    )


def bars_html(rows):
    out = []
    for level, fraction, text in rows:
        info = LEVELS[level]
        out.append(
            f'<div class="bar-row"><div class="bar-label">{info["label"]}</div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{max(fraction, 0) * 100:.0f}%;background:{info["bar"]}"></div></div>'
            f'<div class="bar-val">{text}</div></div>'
        )
    return squash("".join(out))


def pet_svg(level):
    """Draw Muse. The expression, colours and animation all depend on the stress level."""
    body = {"low": "#FFD6BA", "medium": "#E4D4F4", "high": "#C6D0EC"}[level]
    inner_ear = {"low": "#FFC0D3", "medium": "#F3C6E0", "high": "#E3CBE8"}[level]
    cheek = {"low": 0.8, "medium": 0.5, "high": 0.3}[level]
    tilt = {"low": 0, "medium": 9, "high": 32}[level]
    sink = {"low": 0, "medium": 2, "high": 9}[level]
    ink = "#4A3F5C"

    ears = (
        f'<g transform="rotate({-tilt} 80 78)"><polygon points="44,92 56,36 98,66" fill="{body}"/>'
        f'<polygon points="58,84 64,52 88,70" fill="{inner_ear}"/></g>'
        f'<g transform="rotate({tilt} 140 78)"><polygon points="176,92 164,36 122,66" fill="{body}"/>'
        f'<polygon points="162,84 156,52 132,70" fill="{inner_ear}"/></g>'
    )
    if level == "high":
        tail = f'<path d="M184 168 Q208 184 200 206" stroke="{body}" stroke-width="14" stroke-linecap="round" fill="none"/>'
    else:
        tail = (
            f'<g class="tail tail-{level}"><path d="M184 160 Q214 150 206 118" stroke="{body}" '
            'stroke-width="14" stroke-linecap="round" fill="none"/></g>'
        )
    feet = f'<ellipse cx="80" cy="192" rx="22" ry="12" fill="{body}"/><ellipse cx="140" cy="192" rx="22" ry="12" fill="{body}"/>'
    whiskers = (
        f'<g stroke="{ink}" stroke-width="2" stroke-linecap="round" opacity=".25">'
        '<path d="M40 128 L62 130"/><path d="M40 140 L62 137"/><path d="M180 128 L158 130"/><path d="M180 140 L158 137"/></g>'
    )
    cheeks = (
        f'<ellipse cx="58" cy="136" rx="12" ry="7" fill="#FFB3C6" opacity="{cheek}"/>'
        f'<ellipse cx="162" cy="136" rx="12" ry="7" fill="#FFB3C6" opacity="{cheek}"/>'
        '<ellipse cx="110" cy="129" rx="5.5" ry="3.8" fill="#E58AA8"/>'
    )

    if level == "low":
        eyes = (
            f'<ellipse cx="82" cy="112" rx="10" ry="12.5" fill="{ink}"/><circle cx="85" cy="107" r="4.2" fill="#fff"/><circle cx="79" cy="117" r="2" fill="#fff"/>'
            f'<ellipse cx="138" cy="112" rx="10" ry="12.5" fill="{ink}"/><circle cx="141" cy="107" r="4.2" fill="#fff"/><circle cx="135" cy="117" r="2" fill="#fff"/>'
        )
        brows = ""
        mouth = '<path d="M93 138 Q110 166 127 138 Z" fill="#D9577B"/><ellipse cx="110" cy="147" rx="8" ry="4.5" fill="#FF9EB5"/>'
        star = "M0 -9 L2.5 -2.5 L9 0 L2.5 2.5 L0 9 L-2.5 2.5 L-9 0 L-2.5 -2.5 Z"
        extras = (
            f'<g transform="translate(26,64)"><path class="twinkle" d="{star}" fill="#FFD36E"/></g>'
            f'<g transform="translate(196,52) scale(.8)"><path class="twinkle" style="animation-delay:.6s" d="{star}" fill="#FFB3C6"/></g>'
            f'<g transform="translate(194,152) scale(.6)"><path class="twinkle" style="animation-delay:1.2s" d="{star}" fill="#CDB4DB"/></g>'
        )
    elif level == "medium":
        eyes = (
            f'<ellipse cx="82" cy="114" rx="8.5" ry="9.5" fill="{ink}"/><circle cx="84.5" cy="110.5" r="3" fill="#fff"/>'
            f'<ellipse cx="138" cy="114" rx="8.5" ry="9.5" fill="{ink}"/><circle cx="140.5" cy="110.5" r="3" fill="#fff"/>'
            f'<rect x="70" y="100" width="24" height="8" rx="4" fill="{body}"/><rect x="126" y="100" width="24" height="8" rx="4" fill="{body}"/>'
            f'<path d="M71 108 Q82 111 93 108" stroke="{ink}" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<path d="M127 108 Q138 111 149 108" stroke="{ink}" stroke-width="2" fill="none" stroke-linecap="round"/>'
        )
        brows = f'<g stroke="{ink}" stroke-width="3" stroke-linecap="round" opacity=".65"><path d="M66 99 L94 88"/><path d="M126 88 L154 99"/></g>'
        mouth = f'<path d="M96 144 Q103 138 110 144 T124 144" stroke="{ink}" stroke-width="3" fill="none" stroke-linecap="round"/>'
        extras = '<path class="tear" style="animation-duration:5s" d="M200 84 Q193 98 200 106 Q207 98 200 84 Z" fill="#BFE3F5"/>'
    else:
        eyes = (
            f'<ellipse cx="82" cy="116" rx="10" ry="11" fill="{ink}"/><circle cx="85" cy="112" r="4.4" fill="#fff"/><circle cx="79" cy="120" r="2.2" fill="#fff"/>'
            '<ellipse cx="82" cy="125" rx="8" ry="2.6" fill="#A9D8F0" opacity=".85"/>'
            f'<ellipse cx="138" cy="116" rx="10" ry="11" fill="{ink}"/><circle cx="141" cy="112" r="4.4" fill="#fff"/><circle cx="135" cy="120" r="2.2" fill="#fff"/>'
            '<ellipse cx="138" cy="125" rx="8" ry="2.6" fill="#A9D8F0" opacity=".85"/>'
            f'<polygon points="66,98 98,98 98,106 66,118" fill="{body}"/><polygon points="122,98 154,98 154,118 122,106" fill="{body}"/>'
        )
        brows = (
            f'<g stroke="{ink}" stroke-width="3.5" stroke-linecap="round" opacity=".75"><path d="M62 104 L96 88"/><path d="M124 88 L158 104"/></g>'
            '<g stroke="#9A93BE" stroke-width="2.2" fill="none" stroke-linecap="round" opacity=".55"><path d="M68 131 Q82 139 96 131"/><path d="M124 131 Q138 139 152 131"/></g>'
        )
        mouth = f'<path d="M94 152 Q110 132 126 152" stroke="{ink}" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
        extras = '<path class="tear" d="M70 130 Q63 142 70 149 Q77 142 70 130 Z" fill="#9AD0F0"/>'

    return (
        f'<svg class="pet-svg pet-{level}" viewBox="0 0 220 220" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Muse looks {LEVELS[level]["mood"]}">'
        '<ellipse cx="110" cy="210" rx="62" ry="7" fill="#4A3F5C" opacity=".08"/>'
        f'<g transform="translate(0,{sink})"><g class="body-anim">'
        f'{tail}{feet}{ears}<ellipse cx="110" cy="122" rx="80" ry="72" fill="{body}"/>'
        f'{whiskers}{cheeks}<g class="blink">{eyes}</g>{brows}{mouth}</g>{extras}</g></svg>'
    )


def pet_card_html(level, bubble, reacting):
    pop = " pop" if reacting else ""
    return squash(
        f'<div class="pet-card pet-bg-{level}">'
        f'<div class="pet-stage{pop}">{pet_svg(level)}</div>'
        f'<div class="bubble">{escape(bubble)}</div>'
        f'<div class="pet-name">Muse is feeling {LEVELS[level]["mood"]}</div></div>'
    )


def prediction_html(level, model_level, probs, preview):
    confidence = prob_value(probs, model_level)
    sub = f'Model prediction: {LEVELS[model_level]["label"]} ({confidence * 100:.0f}% sure)'
    if preview:
        sub += " - preview mode is on"
    rows = [(k, prob_value(probs, k), f"{prob_value(probs, k) * 100:.0f}%") for k in ("low", "medium", "high")]
    return squash(
        '<div class="card-title">Stress prediction</div><div class="pred-top">'
        f'<span class="badge badge-{level}">{LEVELS[level]["label"]} stress</span>'
        f'<span class="pred-sub">{escape(sub)}</span></div>'
    ) + bars_html(rows)


def chips_html(dates, levels):
    chips = []
    for day, lv in zip(dates, levels):
        key = normalize_level(lv) if isinstance(lv, str) else "none"
        label = lv if isinstance(lv, str) else "no prediction"
        letter = {"low": "L", "medium": "M", "high": "H", "none": "-"}[key]
        chips.append(f'<span class="chip chip-{key}" title="{escape(f"{day}: {label}")}">{letter}</span>')
    return squash('<div class="chips">' + "".join(chips) + "</div>")


def set_pet_note(action, level):
    st.session_state["pet_note"] = (level, ACTIONS[action][level])


# ---------------------------------------------------------------- sidebar
st.sidebar.header("Settings")
user_id = st.sidebar.number_input("User ID", min_value=1, value=1, step=1)
preview_level = None
if st.sidebar.toggle("Preview pet moods (demo)"):
    preview_level = st.sidebar.radio("Show Muse as", ["Low", "Medium", "High"]).lower()
    st.sidebar.caption("Preview only: Muse is NOT using the model's prediction right now.")
st.sidebar.caption("StressPet is a wellness companion, not a medical tool.")

# ---------------------------------------------------------------- header
st.markdown(squash(
    '<div class="hero"><div class="hero-icon">\U0001F431</div><div>'
    '<div class="hero-title">StressPet</div>'
    '<div class="hero-sub">Meet Muse, your wellness companion. Log your day and see how your habits may affect stress.</div>'
    '</div></div>'
), unsafe_allow_html=True)

tab_today, tab_history = st.tabs(["Today", "History"])

# ================================================================ TODAY
with tab_today:
    left, right = st.columns([1, 1.1], gap="large")
    saved_now = False
    pred = None

    with left:
        with st.container(key="card_checkin"):
            st.markdown('<div class="card-title">Daily check-in</div>', unsafe_allow_html=True)
            sleep_hours = st.slider("Sleep (hours)", 0.0, 12.0, 7.0, 0.5)
            study_hours = st.slider("Study (hours)", 0.0, 12.0, 3.0, 0.5)
            screen_hours = st.slider("Screen time (hours)", 0.0, 16.0, 4.0, 0.5)
            mood_score = st.radio("How is your mood?", [1, 2, 3, 4, 5], index=2, horizontal=True,
                                  format_func=lambda m: MOODS[m])
            st.markdown(squash(
                '<div class="stats">'
                + stat_card("\U0001F634", "Sleep (h)", sleep_hours, "sleep")
                + stat_card("\U0001F4DA", "Study (h)", study_hours, "study")
                + stat_card("\U0001F4F1", "Screen (h)", screen_hours, "screen")
                + "</div>"
            ), unsafe_allow_html=True)

            if st.button("Save today's check-in", type="primary"):
                payload = {
                    "user_id": int(user_id),
                    "date": str(date.today()),
                    "sleep_hours": sleep_hours,
                    "study_hours": study_hours,
                    "screen_time_hours": screen_hours,
                    "mood_score": mood_score,
                }
                with st.spinner("Saving..."):
                    r = call_api("POST", "/checkins/", json=payload)
                if r is not None:
                    if r.status_code == 200:
                        saved_now = True
                        st.success("Saved! Muse got your check-in.")
                    elif r.status_code == 409:
                        st.info("You already checked in today. Come back tomorrow!")
                    elif r.status_code == 404:
                        st.warning("That user does not exist. Check the User ID in the sidebar.")
                    elif r.status_code == 422:
                        st.warning("Some values look invalid. Please check the sliders.")
                    else:
                        st.error(f"Something went wrong ({r.status_code}). Please try again.")

    with right:
        with st.spinner("Muse is thinking..."):
            r = call_api("POST", "/predict", json={
                "sleep_hours": sleep_hours,
                "study_hours": study_hours,
                "screen_time_hours": screen_hours,
                "mood_score": mood_score,
            })
        if r is not None and r.status_code == 200:
            pred = r.json()
        elif r is not None:
            st.error(f"Muse could not get an estimate ({r.status_code}).")

        if pred is not None:
            model_level = normalize_level(pred["stress_level"])
            level = preview_level or model_level

            if saved_now:
                bubble = SAVE_REACTIONS[level]
                st.toast("Check-in saved!", icon="\U0001F63A")
            else:
                note = st.session_state.get("pet_note")
                bubble = note[1] if note and note[0] == level else BUBBLES[level]

            st.markdown(pet_card_html(level, bubble, saved_now), unsafe_allow_html=True)

            a1, a2, a3 = st.columns(3)
            a1.button("Give a hug", on_click=set_pet_note, args=("hug", level))
            a2.button("Play", on_click=set_pet_note, args=("play", level))
            a3.button("Take a break", on_click=set_pet_note, args=("break", level))

            with st.container(key="card_prediction"):
                st.markdown(prediction_html(level, model_level, pred["probabilities"], bool(preview_level)),
                            unsafe_allow_html=True)

    if pred is not None:
        with st.container(key="card_tips"):
            st.markdown('<div class="card-title">Muse\'s tips for you</div>', unsafe_allow_html=True)
            tips = list(pred["recommendations"]) + EXTRA_TIPS[level]
            tip_cols = st.columns(2)
            for i, tip in enumerate(tips):
                tip_cols[i % 2].markdown(f'<div class="tip tip-{level}">{escape(tip)}</div>', unsafe_allow_html=True)

# ================================================================ HISTORY
with tab_history:
    with st.spinner("Loading history..."):
        hist = call_api("GET", f"/history/{int(user_id)}", params={"limit": 30})

    rows = None
    if hist is not None:
        if hist.status_code == 200:
            rows = hist.json()
        else:
            st.error(f"Could not load history ({hist.status_code}).")

    if rows is not None and not rows:
        st.info("No check-ins yet for this user. Save your first one in the Today tab.")
    elif rows:
        h = pd.DataFrame(rows)
        h["date"] = pd.to_datetime(h["date"])
        h = h.sort_values("date")

        with st.container(key="card_streak"):
            st.markdown('<div class="card-title">Your last check-ins</div>', unsafe_allow_html=True)
            recent = h.tail(14)
            st.markdown(chips_html(recent["date"].dt.date, recent["stress_level"]), unsafe_allow_html=True)
            st.markdown('<div class="legend">L = low, M = medium, H = high, - = no prediction. Oldest on the left.</div>',
                        unsafe_allow_html=True)

        with st.container(key="card_trends"):
            st.markdown('<div class="card-title">Trends</div>', unsafe_allow_html=True)
            trend = h.dropna(subset=["stress_level"]).copy()
            if len(trend) < 2:
                st.caption("The stress trend needs at least 2 check-ins that have a stress prediction.")
            else:
                level_number = {"low": 1, "medium": 2, "high": 3}
                trend["stress (1 = low, 3 = high)"] = trend["stress_level"].map(lambda x: level_number[normalize_level(x)])
                st.line_chart(trend.set_index("date")["stress (1 = low, 3 = high)"], color="#E9A63F")
            st.caption("Sleep, screen time and study hours")
            st.line_chart(h.set_index("date")[["sleep_hours", "screen_time_hours", "study_hours"]],
                          color=["#8E7CC3", "#F28B96", "#7CCBA5"])
            st.caption("Mood (1 = bad, 5 = great)")
            st.line_chart(h.set_index("date")["mood_score"], color="#FF9EB5")

        with st.container(key="card_analytics"):
            st.markdown('<div class="card-title">Lifestyle analytics</div>', unsafe_allow_html=True)
            ins = call_api("GET", f"/insights/{int(user_id)}")
            if ins is not None and ins.status_code == 200:
                d = ins.json()
                st.markdown(squash(
                    '<div class="stats">'
                    + stat_card("\U0001F634", "Avg sleep (h)", d["average_sleep_hours"], "sleep")
                    + stat_card("\U0001F4DA", "Avg study (h)", d["average_study_hours"], "study")
                    + stat_card("\U0001F4F1", "Avg screen (h)", d["average_screen_time_hours"], "screen")
                    + stat_card("\U0001F642", "Avg mood (1-5)", d["average_mood"], "mood")
                    + "</div>"
                ), unsafe_allow_html=True)
                st.caption(f"Based on your last {d['days_used']} check-ins ({d['from']} to {d['to']}).")
                counts = d["stress_level_counts"]
                total = sum(counts.values())
                if total:
                    by_level = {}
                    for name, n in counts.items():
                        key = normalize_level(name)
                        by_level[key] = by_level.get(key, 0) + n
                    st.markdown(bars_html([(k, by_level[k] / total, f"{by_level[k]} days")
                                           for k in ("low", "medium", "high") if k in by_level]),
                                unsafe_allow_html=True)
            if len(h) >= 5:
                corr = h["sleep_hours"].corr(h["mood_score"])
                if pd.notna(corr):
                    st.write(f"Sleep and mood correlation in your history: {corr:.2f} "
                             f"(based on {len(h)} days; a link is not proof of cause).")

        with st.container(key="card_table"):
            st.markdown('<div class="card-title">All check-ins</div>', unsafe_allow_html=True)
            table = h.sort_values("date", ascending=False)[
                ["date", "sleep_hours", "study_hours", "screen_time_hours", "mood_score", "stress_level"]
            ].copy()
            table["date"] = table["date"].dt.date
            st.dataframe(table, hide_index=True)

st.markdown('<div class="disclaimer">StressPet is a wellness companion, not a medical tool. '
            'If you feel low for many days, please talk to someone you trust or a professional.</div>',
            unsafe_allow_html=True)

