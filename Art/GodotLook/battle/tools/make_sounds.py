"""Makes the battle's placeholder sounds from scratch, so there is no license to track.

Run: python make_sounds.py   It writes ../sounds/*.wav. Needs only Python.
"""
import math, pathlib, random, struct, wave

RATE = 44100
random.seed(3)
OUT = pathlib.Path(__file__).resolve().parent.parent / "sounds"


def save(name, seconds, sample):
    data = [max(-1.0, min(1.0, sample(i / RATE))) for i in range(int(RATE * seconds))]
    with wave.open(str(OUT / name), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
        f.writeframes(b"".join(struct.pack("<h", int(v * 32000)) for v in data))


def tone(t, hz): return math.sin(2 * math.pi * hz * t)
def noise(): return random.uniform(-1, 1)


# The cue rises and ends exactly when the hit lands. battle.gd starts it 0.22 seconds before.
save("SW_Battle_Cue.wav", 0.22, lambda t: 0.35 * (t / 0.22) ** 2 * tone(t, 900 + 2600 * t))
save("SW_Battle_Parry.wav", 0.7, lambda t: 0.4 * math.exp(-7 * t) * (tone(t, 1480) + 0.6 * tone(t, 2217) + 0.4 * tone(t, 3730)) / 1.6 + 0.25 * noise() * math.exp(-70 * t))
save("SW_Battle_Dodge.wav", 0.28, lambda t: 0.28 * noise() * math.sin(math.pi * t / 0.28) ** 2)
save("SW_Battle_Hit.wav", 0.4, lambda t: 0.75 * math.exp(-13 * t) * tone(t, 95 - 90 * t) + 0.4 * noise() * math.exp(-38 * t))
