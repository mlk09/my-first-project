# Lambda Part 2: map() and filter() (cream theme, 26.5 s)

A follow-up to EP 25 (lambda), which got about 1.1k views. It targets the next searches those viewers make (python map, python filter, map lambda python).

**Video:** `output/Python_ki_Pathshala_Lambda2_Map_Filter.mp4` (26.5 s, 1080×1920 HD, works without a voice-over)
**Thumbnails:** `output/Lambda2_Map_Filter_thumbnail_1080x1920.jpg` (Short) and `output/Lambda2_Map_Filter_thumbnail_1280x720.jpg`
**Look:** the same cream theme as EP 28–29.
**Rebuild:** `python3 edit37/build_lambda2.py` · `python3 edit37/make_thumbnail.py`
**Voice-over:** `VOICE_ELEVENLABS.md`

| Time | Scene |
|---|---|
| 0.0–3.0 | Hook: **LOOP KI CHHUTTI!** + indigo **map()**, the ribbon "LAMBDA PART 2!" and the mascot saying "1 line mein!" |
| 3.0–7.5 | **LAMBDA KI FACTORY:** tiles 1, 2, 3 go through a **map (x * 2)** machine and come out as 2, 4, 6; tiles 1–4 go through a **filter (x%2 == 0)** machine, so 2 and 4 pass and 1 and 3 drop with a red cross |
| 7.5–13.5 | Editor: `map(lambda x: x*2, nums)` and `filter(lambda x: x%2==0, nums)` (glowing boxes on map / filter) → Run → **[2, 4, 6, 8]** and **[2, 4]** ✅ |
| 13.5–19.5 | Editor: `d = map(...)`, then `print(d[0])` → **TypeError: 'map' object is not subscriptable**, with a red flash, shake and **ERROR!**, then "map KO list() MEIN LAPETO!" |
| 19.5–23.0 | **QUIZ:** `nums = [1, 2, 3, 4, 5]`, `f = filter(lambda x: x>2, nums)`, `print(len(list(f)))` → "2? 3? ya 5?" |
| 23.0–26.5 | End screen, then **NEXT: EP 30 GAME** |

---

## Title (pick one; paste without any ⭐)

1. **Python map() aur filter() Kya Hai? 🔥 lambda Ke Saath Examples | Python in Hindi #shorts** (recommended)
2. **Loop Ki Chhutti! 😎 Ek Line Mein Poori List Badlo | Python lambda Part 2 #shorts**
3. **'map' object is not subscriptable? 🤯 Python map filter lambda | Python Hindi #shorts**

## Description (no angle brackets)

```
Python map() aur filter() kya hain? 🔥 lambda ke saath ek line mein poori list badlo, bina loop ke!

Python ki Pathshala, jahan coding se darr nahi, dosti hoti hai! 🐍
Lambda Part 2! map() list ke har item par lambda lagata hai, jaise factory ki machine: 1, 2, 3 andar gaye, 2, 4, 6 bahar aaye. filter() sirf woh items rakhta hai jinke liye lambda True deta hai. Dono ka result dekhne ke liye list() mein lapeto.

Is video mein seekho:
✅ map() + lambda se har item badalna
✅ filter() + lambda se sirf sahi items rakhna
✅ list() kyun zaroori hai
✅ TypeError: 'map' object is not subscriptable ka fix

💻 Code from the video:
nums = [1, 2, 3, 4]
d = map(lambda x: x*2, nums)
e = filter(lambda x: x%2==0, nums)
print(list(d))      # [2, 4, 6, 8]
print(list(e))      # [2, 4]

🧠 Quiz: nums = [1, 2, 3, 4, 5] par filter lagao jo sirf 2 se bade numbers rakhe (x greater than 2), phir print(len(list(f))). Output kya hoga: 2, 3 ya 5? Comment karo 👇

👉 Part 1: EP 25, lambda function
👉 Next: EP 30, Mini project: Number Guessing Game
📚 Poori Python Basics (Hindi) playlist dekho, roz ek naya concept!

#Python #PythonLambda #PythonMap #PythonFilter #PythonInHindi #LearnPython #PythonTutorial #PythonForBeginners #PythonKiPathshala #programming
```

## Tags

```
python map, python filter, map function in python, filter function in python, python map lambda, python filter lambda, python lambda, lambda function python, map and filter in python, python lambda in hindi, map object is not subscriptable, python one liners, python for beginners, python tutorial in hindi, learn python, python ki pathshala, python shorts
```

## Pinned comment (pin it an hour after posting)

> ✅ Quiz ka sahi answer: **3**! filter sirf 2 se bade numbers rakhta hai: 3, 4, 5, to len = 3. 🔥 Bonus: list(map(lambda x: x*x, [1, 2, 3])) kya dega? 👇

(Bonus answer: **[1, 4, 9]**.)

## Tip to ride the 1.1k-view lambda video

In the comments of the EP 25 lambda Short, pin or add a line saying "Part 2 aa gaya: map aur filter 👉" and link the new Short. On YouTube Studio, also set the EP 25 Short's **related video** to this one.
