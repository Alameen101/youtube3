# The channel formula (decided 16 December 2026)

Use this for the next 8 videos, without changing it, then judge from YouTube Studio numbers (impressions, click-through rate, average view duration, retention graph).

**Changed 22 December 2026 after the Video 9 research** (`research/REPORT_2026-12-22_video9_topic.md`): new lane, sharper title and thumbnail rules, 10–12 minutes. The new lane starts with Video 9, once the owner agrees to the topic.

## What the evidence says (YouTube public search and channel pages, 15–16 December)
- The biggest recent hits in this niche are about **how ordinary servicemen lived and survived** inside the machines, not about the machines:
  - "How Submarine Sailors Sleep, Eat, and Survive for Months Underwater": 4.0M in 10 months
  - "How Bad is the Smell in a Cold War Submarine?": 2.57M in 6 months
  - "How Aircraft Carrier Crews EAT, SLEEP & SURVIVE": 2.05M in 7 months
  - "How U.S. Submarine Sailors Survive 6 Months With No Sunlight or Fresh Air": 1.6M in 7 months
  - "13 Weeks of Hell: Inside Marine Corps Boot Camp San Diego": 921K in 4 months
- **This is the only format where brand-new small channels are getting 100K+ views now**: 1960s Navy boot camp (190K, 136K, 102K in one month), 1960s Marine boot camp (339K, 90K), 1960s Air Force basic training (121K, 74K). The owner's friend's channel grows on the same thing.
- Machine stories, "what if" stories and holiday stories gave us 3 views (videos 3 and 5).
- Even big channels miss most of the time: Destinations of History's recent uploads mostly get 7K–40K, with one 1.6M breakout. Consistency matters more than any single video.

## 1. Topic (lane changed 22 December 2026)
**1960s Marine Corps boot camp and training, told with real footage.** National Archives film and photos only. No recruit deaths, no abuse cases, no combat gore.

- **Why:** 32% of this lane's videos from the last 31 days passed 10,000 views (14% for military videos on small channels in general). Navy ship life, the lane of 20 December, had cooled to 0% for videos under a week old.
- **Who does what (owner's decision, 24 December 2026, from Video 10):** the owner does the topic research and sends the topic. Claude checks that there is enough real film and that the facts have two sources, then writes the script.
- **Judge every topic by the last 7–14 days**, and list the misses next to the hits.
- **Never copy a winning title.** Copies got a median of 366 views. Same crowd, new question.
- **Best kind of question:** Marines arguing with Marines (which years, which depot, which era had it harder). Four of five such videos passed 30,000. Marines against the Army or Navy: weak.
- **Weak:** first night, first 24 hours, comparing all branches, "how difficult was…".
- Give the lane three videos before judging it.
- **24 December 2026, to watch:** Video 8 (1960s Navy life) got about 250 views in one day on day 4, while Video 9 (boot camp) stood at 67 after two days. One day proves little. If Video 8 keeps going on 25 December, 1960s Navy life goes back on the list next to boot camp, because the next video is shown first to the people who watched the last one that worked.

## 2. Title
**Every title ends with "(Real Footage)"** and names a decade or the war. A question or a comparison that viewers have a side in. Search the exact wording before use.

## 3. Thumbnail
- **Two people or two sides facing off**, not one face alone. The left man looks to the right, the right man looks to the left.
- One short line that speaks to the man who was there ("WHICH ONE WERE YOU?"). With two sides, one label or number on each ("12 WEEKS", "8 WEEKS"). One word or number in yellow. It must read at phone size.
- A frame from the real film works as well as an AI picture, and only then may the red tag say "REAL FOOTAGE".
- Real frames: make a clean still with `channel/film_still.py`, then darken the background behind the man and put light on his face (example: `videos/09-12-weeks-vs-8-weeks/edit/thumb9.py`).
- Keep the bottom right corner clear for YouTube's time stamp: at 1920 pixels wide, words at the bottom end before 1670. Always look at it at phone size (360 pixels wide) with a time stamp drawn on it.
- ChatGPT pictures: check hats, uniforms and gear against the real film before using them. Veterans see mistakes at once.

## 4. Video structure (10–12 minutes, never over 12)
1. **0:00–0:20, the hook.** Start inside the moment (the bus arriving, the hatch closing), with the strongest real clip. Say the hardship and the promise: what the viewer will find out. No logo, no title card, no "in this video".
2. **0:20–0:45, the stakes.** Who he is, the year, why it mattered in the Cold War. One sentence each.
3. **The body: 6–8 moments of 60–90 seconds**, in time order (day 1, week 1, …). Each moment opens with a question the viewer has ("Where did they sleep?") and ends pointing to the next one ("But the worst part came at night.").
4. **Halfway (about 4:30), the worst part.** The hardest moment goes here to hold people in the middle.
5. **The ending.** What it made of these men, then one line pointing to the next video, then the end screen (15–20 s). No long goodbye.
- A comparison video uses rounds with a score on screen, and gives the verdict near the end.
- End with a question viewers can answer from their own life (year, depot, weeks, platoon).
- **No chapter title cards** that stop the story (the "FILE 01" cards in videos 4–6). Chapters stay in the description only.
- A short subscribe ask once, around 2:00, after the first good moment.
- Real people speaking: only from real archive film, with their real words.

## 5. Schedule
**Two videos a week** (owner's decision, 17 December 2026), on two fixed days: **Thursday and Sunday**. Each video gets at least 3 days before the next one goes up. Upload at the same time of day each time.
