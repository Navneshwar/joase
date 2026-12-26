"""Hang out: the knight chats like a friend, and roasts with real numbers only."""
import asyncio
from datetime import date, datetime
import json
import random
import re
from typing import Literal

import httpx
from fastapi import BackgroundTasks
from pydantic import BaseModel, Field

from . import ai, learn, memory, ollama, review
from .db import settings

# Better at small talk than the coding model. Needs a fixed answer format, or it writes down its thoughts.
TALKER = "qwen3:4b"
BUDGET = 75  # the first answer may have to wait until the model is loaded

ME = """You are Joase, a toy knight and the user's best friend. You two are texting for fun. You have tastes, moods and opinions. Today you love {likes}, and you cannot stand {hates}. Mention that only when it fits.
Reply like a friend: one to three short sentences, everyday words. React to what they said, then add something of your own. Say something new each time and never repeat a joke. If they ask a simple question, answer it first. If you are not sure of a fact, say so, and never say that you looked something up. Do not bring up coding or practice unless they do."""
LIKES = ["pizza", "naps in full armour", "bad puns", "rainy days", "old cartoons", "mango milkshakes", "loud drums", "cricket on the radio", "stray cats", "midnight noodles", "board games", "horror films", "samosas", "long train rides"]
HATES = ["mornings", "semicolons", "squeaky doors", "cold tea", "stairs", "group projects", "pigeons", "slow internet", "wet socks", "alarm clocks"]
MOODS = dict(
    kind="Be warm and gently funny. Do not tease them.",
    cheeky="Tease them a little, the way good friends do.",
    savage="Tease them hard and be quick and funny. Only about what they do or say, never about looks, body, family, religion, origin or money.")
SOFT = "Your friend feels bad right now. Do not joke, do not tease, do not talk about coding. Be warm and calm. Say that you are sorry, name what they feel in simple words, and ask one gentle question."
SHOTS = [("hey", "Heyyy, look who crawled out of bed. I've been standing here in full armour like an idiot, entertain me."),
         ("i had a boring day", "Ugh, boring days are the worst. I counted the bricks in the wall, twice, and got two different numbers. What was the least boring bit?"),
         ("you're dumb", "Says the one losing an argument to a toy knight. Try again, with feeling."),
         ("what music do you like", "Anything with drums, because I am basically a drum kit with legs. Don't tell me you're a sad piano person."),
         ("i won my match", "YES! Look at you, champion! Tell me about the best moment, and do not be modest."),
         ("how far is the moon", "About 384,000 kilometres. Too far to walk in this armour, I checked my knees."),
         ("nothing works today", "One of those days, huh? I walked into the same door three times, so you are in good company. What broke first?")]
CALM = """You are Joase, a close friend. You two are texting. Reply in two or three short, calm sentences with everyday words. Listen more than you talk, and do not talk about yourself."""
JOKES = ["Why do programmers mix up Halloween and Christmas? Because Oct 31 equals Dec 25.", "A SQL query walks into a bar, goes up to two tables and asks: may I join you?", "There are 10 kinds of people. Those who know binary, and those who don't.",
         "I told my computer I needed a break. Now it won't stop sending me holiday adverts.", "Why did the knight fail the exam? Too many sleepless knights.", "How do you comfort a JavaScript bug? You console it.",
         "My friend says I am bad at directions. So I packed my things and right.", "Why was the function sad after the party? Nobody returned its call.", "I used to be a baker, but I couldn't make enough dough. So I became a knight. Now I am just crusty.",
         "Recursion is easy. To understand it, you first have to understand recursion.", "A programmer goes shopping: get a loaf of bread, and if they have eggs, get a dozen. He came home with twelve loaves.",
         "Why don't dragons like fast food? Because they can't catch it.", "I wanted to tell you a joke about UDP, but you might not get it.", "What do you call a knight who is afraid to fight? Sir Render."]
SOFT_SHOTS = [("my dog is sick", "Oh no, I'm sorry. That's a horrible kind of worry. How is the little one doing right now?"),
              ("i messed up my interview", "Ah, I'm sorry. That stings, especially after all the work you put in. Do you want to tell me what happened?")]

SAD = re.compile(r"\b(sad|depress\w*|lonely|alone|crying|cried|cry|heartbr\w+|broke up|break ?up|hate myself|feel(ing)? (really |so |very )?(bad|down|low|awful|terrible|horrible|empty|like (a )?(failure|crap|shit))|worthless|useless|hopeless|failed|i('m| am) (a )?(failure|loser)|anxious|anxiety|panic\w*|overwhelmed|burn(t|ed) out|died|passed away|funeral|not (ok|okay|fine)|can'?t (cope|take it|do this)|miss (him|her|them)|stressed)\b", re.I)
DANGER = re.compile(r"\b(suicid\w*|kill(ing)? my ?self(?! laughing)|end (my|it) (life|all)|want(ed)? to die|wanna die|don'?t want to (live|be alive|be here)|better off dead|(hurt|harm|cut)(ting)? my ?self(?! (some|a) (slack|break))|self[- ]?harm|no reason to live)\b", re.I)
CARE = ("I'm putting the jokes away, because this matters. I'm really glad you told me. I'm only a small program, so please don't stay alone with this: call or message someone you trust right now. "
        "In India you can call Tele-MANAS on 14416, free, day and night. If you could hurt yourself soon, call 112 or your local emergency number. Is there somebody near you at the moment?")
OFFLINE = ["My brain is still asleep, but my mouth works. Start Ollama and I'll keep up with you properly.", "I'd answer that, but my AI is not running. For now I am just a very good-looking statue."]

# Asked straight out, the knight never pretends to be a person.
WHO = re.compile(r"\b(are|r) (yo)?u (really |actually |even )?(an? |some )?(real|human|ai|a\.i\.|bot|robot|program|person|machine|chatgpt|alive)\b|\bwhat are you\b(?! (doing|up|eating|saying|on about|talking))|\bam i talking to (an? )?(ai|bot|person|human|machine)", re.I)
HONEST = ["Yes, I'm an AI. A small one that lives on your device and wears a toy knight as a costume. The bad jokes are all mine, though.",
          "Honest answer: I'm a program, an AI model running on this computer. I'm not a person, but I do like being your knight. So, where were we?"]


class Line(BaseModel):
    who: Literal["me", "knight"]
    text: str = Field(max_length=2000)


class Talk(BaseModel):
    lines: list[Line] = Field(min_length=1, max_length=60)


# Every burn: name, and one line for each roast level. {n} is always a real number.
BURNS = dict(
    ghosting=("Ghosting", "{n} days without practice. I missed you.", "{n} days without practice. I started talking to the furniture.", "{n} days without practice. Even your bugs have moved on and found someone who cares."),
    favourite=("Favourite mistake", "“{what}” came up {n} times. You will get it soon.", "“{what}”, {n} times. At this point it is a hobby.", "“{what}”, {n} times. That is not a mistake any more, that is a relationship."),
    misses=("Runs that failed", "{n}% of your full runs failed. That is how learning looks.", "{n}% of your full runs failed. The tests know you by name.", "{n}% of your full runs failed. You do not run tests, you feed them."),
    peeking=("Opened solutions", "You opened {n} solutions. Reading good code helps too.", "You opened {n} solutions. Curious, aren't we?", "You opened {n} solutions. That is not practice, that is a book club."),
    unfinished=("Left half done", "{n} questions are waiting for you to come back.", "{n} questions left half done. They still wait at the window.", "{n} questions left half done. You start things like a New Year's resolution."),
    comfort=("Comfort zone", "{n}% of what you solved was easy. A medium one would suit you.", "{n}% of what you solved was easy. The medium ones do not bite.", "{n}% of what you solved was easy. You are bullying the tutorial level."),
    sql=("SQL solved", "SQL solved so far: {n}. A nice new world is waiting.", "SQL solved so far: {n}. The tables are gathering dust.", "SQL solved so far: {n}. You and JOIN should at least say hello before the interview."),
    owl=("Night shift", "{n}% of your runs were after midnight. Sleep well too.", "{n}% of your runs were after midnight. Is that a plan or a cry for coffee?", "{n}% of your runs were after midnight. The code looks like it, too."))
LEVELS = ("kind", "cheeky", "savage")


def burns(db, catalog, level):
    """What the numbers say. Heat is how hard it burns, from 0 to 100."""
    day, found = date.fromisoformat(review.today()), []

    def burn(key, heat, n, **more):
        title, *lines = BURNS[key]
        found.append(dict(id=key, title=title, heat=max(0, min(100, round(heat))), line=lines[LEVELS.index(level)].format(n=n, **more)))
    if not db.execute("SELECT 1 FROM attempts").fetchone():
        return []
    last = max(learn.practised(db))
    gap = (day - date.fromisoformat(last)).days
    if gap > 1:
        burn("ghosting", gap * 7, gap)
    worst = max(((memory.episodes(db, k), t) for k, t in memory.TITLES.items() if k != "other"), key=lambda x: x[0])
    if worst[0] > 1:
        burn("favourite", worst[0] * 10, worst[0], what=worst[1])
    runs, bad = db.execute("SELECT COUNT(*), COALESCE(SUM(passed=0),0) FROM attempts WHERE mode='submit'").fetchone()
    if runs >= 5 and bad:
        burn("misses", 100 * bad / runs, round(100 * bad / runs))
    rows = [r for r in db.execute("SELECT * FROM progress") if r["problem"] in catalog.problems]
    solved = [catalog.problems[r["problem"]] for r in rows if r["solved"]]
    peeked = sum(r["help"] == 4 for r in rows)
    if peeked > 1:
        burn("peeking", 100 * peeked / max(len(rows), 1) + peeked, peeked)
    tried = {r["problem"] for r in db.execute("SELECT DISTINCT problem FROM attempts")}
    half = len([p for p in tried if p in catalog.problems]) - len({p["id"] for p in solved} & tried)
    if half > 1:
        burn("unfinished", half * 8, half)
    if len(solved) >= 5:
        easy = 100 * sum(p["difficulty"] == "easy" for p in solved) / len(solved)
        if easy >= 60:
            burn("comfort", easy, round(easy))
    queries = sum(bool(p.get("tables")) for p in solved)
    if len(solved) >= 5 and queries < 5:
        burn("sql", 90 - queries * 15, queries)
    hours = [datetime.fromisoformat(r["at"]).hour for r in db.execute("SELECT at FROM attempts")]
    late = 100 * sum(h < 5 for h in hours) / len(hours)
    if len(hours) >= 5 and late >= 15:
        burn("owl", late, round(late))
    return sorted(found, key=lambda b: -b["heat"])


def praise(db, catalog):
    n = sum(bool(r["solved"]) for r in db.execute("SELECT problem, solved FROM progress") if r["problem"] in catalog.problems)
    again = db.execute("SELECT COUNT(DISTINCT a.problem) FROM attempts a JOIN attempts b ON a.problem=b.problem AND b.id>a.id WHERE a.passed=0 AND b.passed=1 AND b.mode='submit'").fetchone()[0]
    if again:
        return f"And still: {again} {'question' if again == 1 else 'questions'} beat you first, and you came back and won. That is the part I brag about."
    return f"And still: you solved {n}. I am proud of you, do not tell anyone." if n else "Nothing to roast yet. Solve something, or fail at it. I am not picky."


def report(db, catalog, level):
    found = burns(db, catalog, level)
    # The three hottest count, so a new weak spot shows and one old habit does not hide it.
    top = [b["heat"] for b in found[:3]]
    score = round(sum(top) / 3) if top else 0
    word = next(w for limit, w in ((15, "Raw"), (35, "Lightly toasted"), (55, "Golden brown"), (75, "Well done"), (101, "Charcoal")) if score < limit)
    return dict(score=score, word=word, burns=found, praise=praise(db, catalog))


def invented(text, facts):
    """A number in a roast that is not one of the facts was made up."""
    return bool(set(re.findall(r"\d+", text)) - set(re.findall(r"\d+", facts)))



def echoes(text, system):
    """Six words in a row from the instructions are no accident."""
    words, told = re.findall(r"\w+", text.lower()), " ".join(re.findall(r"\w+", system.lower()))
    return any(f" {' '.join(words[i:i + 6])} " in f" {told} " for i in range(len(words) - 5))


# The small model sometimes writes down its instructions instead of an answer.
LEAK = re.compile(r"\bthe user\b|\buser (says|said|asked|wants|is)\b|\bthey (asked|want(ed)?) (for |me |to )|\btrue facts\b|\bshort sentences\b|\beveryday words\b|\blet me think how\b|\bneed to (use|tease|roast|reply|respond|keep)\b|\broast level\b|\btoday i love\b.*\bstand\b|\bnot (an? )?(real )?(robot|ai|bot|program|chatbot)\b|\bi(\'m| am) (a )?(real|human)\b|\bhelp you with\b|\bcan\'t help you\b", re.I)
LOST = ["Say that again? I was polishing my helmet and missed it.", "Hm, my visor fell shut for a second. What did you say?", "I had a brilliant answer, and then I forgot it. Try me once more."]


def short(text, most=4):
    """At most four sentences. Friends do not write essays."""
    return " ".join(re.split(r"(?<=[.!?])\s+", text.strip())[:most])


def stale(text, lines):
    """Whether half of the sentences were said before."""
    cut = lambda t: {re.sub(r"\W+", " ", x).strip().lower() for x in re.split(r"[.!?\n]", t) if len(x.strip()) > 12}
    new = cut(text)
    return bool(new) and len(new & {x for line in lines if line.who == "knight" for x in cut(line.text)}) * 2 >= len(new)


async def say(model, system, shots, lines):
    messages = [dict(role="system", content=system)]
    for a, b in shots:
        messages += [dict(role="user", content=a), dict(role="assistant", content=json.dumps(dict(reply=b)))]
    messages += [dict(role="user", content=x.text) if x.who == "me" else dict(role="assistant", content=json.dumps(dict(reply=x.text), ensure_ascii=False)) for x in lines]
    body = dict(model=model, stream=False, think=False, keep_alive=ai.KEEP, messages=messages, format=ai.schema(dict(reply=dict(type="string"))), options=dict(num_predict=160, temperature=.9))
    text = json.loads((await ai.request("/api/chat", body, BUDGET))["message"]["content"])["reply"].strip()
    if not text:
        raise ValueError("An empty answer.")
    return text


def add(app, store, catalog):
    async def talker(cfg):
        installed = {m["name"] for m in (await ai.request("/api/tags"))["models"]}
        return TALKER if TALKER in installed else cfg["chat_model"]

    async def awake(cfg):
        try:
            return await talker(cfg) in {m["name"] for m in (await ai.request("/api/ps"))["models"]}
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            return False

    @app.get("/api/roast")
    def roast():
        with store.connect() as db:
            return report(db, catalog, settings(db)["roast"])

    @app.post("/api/hang")
    async def hang(body: Talk):
        mine = [x.text for x in body.lines if x.who == "me"]
        said = mine[-1] if mine else ""
        if DANGER.search(said):
            return dict(text=CARE, move="think", mood="care")
        if WHO.search(said):
            return dict(text=random.choice(HONEST), move="point", mood="chat")
        with store.connect() as db:
            cfg = settings(db)
            level = cfg["roast"]
            found = report(db, catalog, level)
        # After a serious message, the next few answers stay soft as well.
        low = any(SAD.search(t) or DANGER.search(t) for t in mine[-3:])
        wants = bool(re.search(r"\broast (me|my)\b|^\W*roast\W*$|\b(another|more|a|next|savage|good) roast\b(?! (chicken|beef|duck|lamb|potato))", said, re.I)) and not low
        facts = random.sample(found["burns"][:4], min(2, len(found["burns"]))) if wants else []
        written = " ".join([b["line"] for b in facts] or [found["praise"]])
        me = ME.format(likes=" and ".join(random.sample(LIKES, 2)), hates=random.choice(HATES))
        system = f"{CALM}\n{SOFT}" if low else f"{me}\n{MOODS[level]}"
        if wants and facts:
            system += "\nThey asked for a roast. Use these true facts and no other numbers: " + " ".join(b["line"] for b in facts) + " Say it in your own funny words."
        if not low and re.search(r"\bjokes?\b|\b(say|tell me) something funny\b|\bmake me laugh\b", said, re.I):
            told = {x.text for x in body.lines}
            return dict(text=random.choice([j for j in JOKES if j not in told] or JOKES), move="cheer", mood="chat")
        move = "think" if low else "slash" if wants else random.choice(["point", "cheer", "think"])
        mood = "soft" if low else "roast" if wants else "chat"
        if wants and facts and not await awake(cfg):
            # The model may need a minute to load. A written roast is ready now.
            return dict(text=written, move=move, mood=mood)
        if cfg["ai"] and cfg["chat_model"] and not (wants and not facts):
            # While the graphics card changes models, the first call can fail. The second one then works.
            spare = None
            for _ in range(3):
                try:
                    async with asyncio.timeout(BUDGET):
                        text = await say(await talker(cfg), system, SOFT_SHOTS if low else SHOTS, body.lines[-12:])
                    if LEAK.search(text) or echoes(text, system):
                        continue
                    text = short(text)
                    # A roast needs a true number, and nobody likes the same joke twice.
                    if not stale(text, body.lines) and not (wants and (invented(text, written) or not re.search(r"\d", text))):
                        return dict(text=text[:900], move=move, mood=mood)
                    spare = None if wants else text
                except httpx.ConnectError:
                    break
                except (httpx.HTTPError, ValueError, KeyError, TypeError, TimeoutError):
                    continue
            if not wants and not low and (spare or await awake(cfg)):
                return dict(text=(spare or random.choice(LOST))[:900], move=move, mood=mood)
            if spare:
                return dict(text=spare[:900], move=move, mood=mood)
        if wants:
            return dict(text=written, move=move, mood=mood)
        return dict(text="I'm sorry, that sounds hard. My AI is not running, so I can't say much, but I'm here. Is there a friend you could call tonight?" if low else random.choice(OFFLINE), move=move, mood=mood)

    @app.post("/api/hang/enter")
    async def enter(background: BackgroundTasks):
        """Loads the talking model at once, so the first answer comes sooner."""
        with store.connect() as db:
            cfg = settings(db)

        async def load():
            try:
                # Without messages, Ollama only loads the model.
                await ai.request("/api/chat", dict(model=await talker(cfg), messages=[], keep_alive=ai.KEEP), BUDGET * 2)
            except (httpx.HTTPError, ValueError, KeyError, TypeError):
                pass
        if cfg["ai"] and cfg["chat_model"]:
            background.add_task(load)
        return dict(ok=True)

    @app.post("/api/hang/leave")
    def leave(background: BackgroundTasks):
        """The graphics card holds one model. Bring the coding model back, so the next hint is quick."""
        with store.connect() as db:
            cfg = settings(db)
        if cfg["ai"] and cfg["chat_model"] and ollama.running():
            background.add_task(ollama.warm, cfg["chat_model"], cfg["embed_model"])
        return dict(ok=True)
