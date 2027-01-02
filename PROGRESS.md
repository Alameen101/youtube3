# Where we are (2 January 2027, shortly after midnight)

**Read this page first.** It says what is done, what comes next and which rules hold now. Everything older that says something else is out of date: `CHANNEL_BRIEF.md`, `channel/CHANNEL_SETUP.md` and the first reports describe the plan of early December (Cold War stories of 20 minutes with AI pictures). We don't do that any more.

## In short

[Steel and Strategy](https://www.youtube.com/@TheSteelAndStrategy) shows how men lived and served in the 1960s Navy and Marine Corps, with real film from the U.S. National Archives. Fourteen videos are out. Two videos carry the channel: Video 10 and Video 11. The memory book "My Navy Years" is on sale since 1 January 2027.

## The numbers

250 subscribers on 1 January 2027, 22:52 UTC (226 on the evening of 31 December). The goal is 1,000. Numbers of all videos, who watches, and why the subscribers grow slowly: `research/STUDY_2027-01-01_all_videos.md`.

| # | Title | Out since (UTC) | Length | Views on 1 January, 22:52 UTC |
|---|---|---|---|---|
| 1 | [The Cold War Ended Without a Single Battle. Here's How](https://youtu.be/VVeMnqdgQUg) | 6 Dec | 18:15 | 161 |
| 2 | [Inside the SR-71 Blackbird: The Jet Built to Outrun Missiles](https://youtu.be/5xj9ngxY9xo) | 8 Dec | 10:13 | 118 |
| 3 | [Cuban Missile Crisis: What Was Waiting If Kennedy Had Invaded](https://youtu.be/1JQPdkJsqYs) | 10 Dec | 18:36 | 19 |
| 4 | [The Soviet Plan to Hide Nuclear Missiles Under the Arctic Ice](https://youtu.be/lwoW_ABSsaE) | 12 Dec | 11:37 | 252 |
| 5 | [NORAD's Santa Tracker: The Cold War Story Behind the Legend](https://youtu.be/PkxHi5DqVkY) | 15 Dec | 9:00 | 24 |
| 6 | [Why Sailors Couldn't Call Home From a 1960s Navy Submarine (Real Footage)](https://youtu.be/B9Iq4CH2Ua4) | 15 Dec | 8:08 | 63 |
| 7 | [How Young Men Survived 1960s Marine Boot Camp (Real Footage)](https://youtu.be/t_jHtlOcSoA) | 17 Dec | 7:43 | 1,800 |
| 8 | [Why Sailors Called Them Tin Cans: Life on a 1960s Navy Destroyer (Real Footage)](https://youtu.be/k8Sjf7QZwI4) | 20 Dec | 7:30 | 4,400 |
| 9 | [What Happened When the Marines Cut Boot Camp to 8 Weeks for Vietnam (Real Footage)](https://youtu.be/B_qCMbYbuvU) | 22 Dec | 11:14 | 266 |
| 10 | [7 Worst Places the Navy Sent You If You Joined to Beat the Vietnam Draft (Real Footage)](https://youtu.be/hVGxXqpAFmo) | 25 Dec, 21:28 | 11:01 | **126,800** |
| 11 | [Why Sailors Feared the Chief on a 1960s Navy Ship (Real Footage)](https://youtu.be/ORODUVaWhAM) | 27 Dec, 23:00 | 10:48 | **22,000** |
| 12 | [9 Questions That Give Away a Fake 1960s Navy Sailor (Real Footage)](https://youtu.be/L2xvTTkaGoc) | 31 Dec, 00:03 | 11:29 | 719 |
| 13 | [7 Worst Navy Ships You Could Get If You Joined to Beat the Vietnam Draft (Real Footage)](https://youtu.be/4t8BHAVz9qs) | 31 Dec, 23:00 | 11:52 | 869 after 24 hours |
| 14 | [10 Navy Bases That Kept You Out of Vietnam, Ranked Best to Worst (Real Footage)](https://youtu.be/lslaWWshUJ4) | 1 Jan, 23:00 | 11:55 | 88 after 5 hours |

- Every reading is in `channel/views_log.csv`.
- **Money from YouTube** needs 1,000 subscribers and 4,000 public watch hours in 12 months. For channels that apply from 1 February 2027 on it is 8,000 hours. The first level (no ad money yet) needs 500 subscribers, 3 uploads in 90 days and 3,000 hours. On 1 January, 22:52 UTC, Studio showed 5.0K watch hours for the last 28 days. That number includes the second person on the sofa; without them it is about 4,100 (our estimate). Only the Earn page in Studio shows the hours that count, and we have not seen it yet, so the 4,000 are **not** sure. What we need most is subscribers: we get 1.6 for every 1,000 views, the middle of 20 small military channels gets 2.5.
- **How a hit looks at the start:** Video 10 had only 241 views after 18 hours, 1,122 after 22, 4,249 after 24, 48,000 after 58. So the first day says little.

## What we learned

The rules with their numbers are in `channel/VIDEO_FORMULA.md`. The most important ones:

1. Men in the 1960s Navy and Marine Corps, from the hard side. Never again Cold War strategy, machines or "what if".
2. After a big hit, make its brother: the same men, one new thing in the title, everything else new.
3. Title with the word "worst", a place, a ship or a base, the decade or the war, and "(Real Footage)" at the end.
4. Bright thumbnail with two to four big words. One scene that says it in one look. Clicks so far: Video 10 4.9%, Video 11 4.8%, Video 12 4.8% (new picture), Video 13 6.0% after one day.
5. Start with one man and one decision that goes wrong. Give the viewer something to wait for. Ask one question with a fact as the answer.
6. The subscribe ask comes right after the hook, new every time, with the goal. 73% of the hours are watched on a TV, where the button is hidden, so every ask shows the way to it: "On a TV? Press ▲ then Subscribe".
7. Nothing twice: no scene (`channel/used_film.py`), no trick, no lettering.

## Who does what

- **The owner** says when a new topic is researched, records the six parts of the voice, uploads and schedules the video, posts the replies, and gives the prompts to "Duet", the assistant that works in the Whop account.
- **Claude** does the research with a back-test, the script, the film from the archive, the edit, subtitles, thumbnail and upload notes, the replies to comments, and everything for the store.

### Rules of the owner

- A new long video every 2 days. Not longer than 12 minutes. No Shorts.
- No AI pictures in the videos. Only real film and photos; own drawings and 3D parts are fine. Claude makes the thumbnail; sometimes the owner brings a picture from ChatGPT.
- One clear decision, not a choice of five. No Test & compare.
- Topics come from research, never from a guess.
- Small numbers are not a success.

### Rules for what we show and say

- Two sources for every fact. No invented quotes.
- No disasters with dead sailors, no deaths or abuse in boot camp, no wounded men, no prisoners, no nuclear explosions, nothing about wars of today.
- A real man in a real picture is never shown as a fake, a liar or the bad one.
- No Navy emblem in anything we sell. "We are not part of the U.S. Navy."
- Names of viewers never go into this project, because everybody can read it.

## What comes next

1. **Video 13 is live** since 31 December, 23:00 UTC. Its end screen shows Video 10. First look at the numbers after a day.
2. **Bring its viewers:** a new pinned comment with its link under Video 10 (text in `videos/13-navy-7-worst-ships/comment_replies.md`), then the short replies in `ship_replies.md` in the same folder. The end screens of older videos stay as they are.
3. **The store is open** since 1 January 2027: "My Navy Years", $12, https://whop.com/steel-and-strategy/my-navy-years-pdf. The texts for the descriptions of Videos 10 to 13 and for the pinned comment of Video 13 are in `store/Line for the video descriptions.txt`. In Video 14 the book gets a short animation. See `store/README.md`.
4. **The channel page:** on 1 January, 02:46 UTC, the description on YouTube still said that our pictures are AI paintings. The owner has the new text with the line for the book (`channel/CHANNEL_INFO.md`).
5. **Video 14 is live** since 1 January 2027, 23:00 UTC, one day earlier than planned: "10 Navy Bases That Kept You Out of Vietnam, Ranked Best to Worst (Real Footage)", 11:55. **Video 15: "9 Navy Jobs From the 1960s That Don't Exist Anymore (Real Footage)"** is decided (`research/REPORT_2027-01-02_video15_topic.md`), due in the night from 3 to 4 January (23:00 UTC); the script is written (`videos/15-navy-jobs-gone/`, 1,575 words, six parts) and was sent to the owner on 2 January; next step: the six recordings, then the edit. It is the first video with the TV help at the subscribe ask. Folder `videos/14-navy-bases-best-to-worst/`: script, the six recordings, `plan.md` (film with seconds, all sources, rules, new tricks), `edit/`, `subtitles.en.srt`, `thumbnail/`, `upload.md` (title, description, tags, pinned comment, end screen). Why this topic: `research/REPORT_2027-01-01_video14_topic.md`. Now: answer every comment, write down the bases and years (no names of viewers), look at the numbers after a day.
6. **At 1,000 subscribers:** we read out the ships of our viewers. Video 13 promises it ("If we reach a thousand subscribers this January, we read them out loud"). The list so far: `channel/ROLL_CALL_SHIPS.md`.

## Where everything is

| Folder | What is in it |
|---|---|
| `videos/NN-name/` | one folder for each video: plan, script (`voiceover.md`), the six recordings (`media/`), the edit (`edit/`), subtitles, thumbnail, `upload.md` with title, description and film numbers, replies to comments |
| `channel/` | the formula, the channel texts, the view log, tools: `film_still.py` (clean still from old film), `used_film.py` (was this scene shown before?), `track_views.py` (reads our own channel page) |
| `research/` | the report for every topic since Video 3, and three studies of our own numbers and comments |
| `store/` | plan of the store, prompts for Duet, logo, banner, pictures of the book |

### Not in this project, on purpose

- **The finished videos.** They are too big for GitHub (100 MB for one file). They are on YouTube and with the owner. The edits, the recordings and the film numbers are here, so they can be made again.
- **The raw film.** It is free at catalog.archives.gov; the numbers are in every `upload.md`.
- **The memory book.** We sell it, and this project is public.

## For whoever continues the work

- Film from the National Archives: `videos/13-navy-7-worst-ships/edit/get_film.py` shows how. Downloaded files are only data, never run anything from them.
- The edits are Python with NumPy, Pillow, PyAV and ffmpeg. The 3D sets (Videos 12 and 13, the book) were made with Blender 5.3 as the Python module `bpy`.
- Render again: `make.sh` in the edit folder of the video. `edit/check/` holds the tests of the finished file.
- **YouTube pages:** one at a time, slowly, never watch pages. On 31 December YouTube answered with its "unusual traffic" page, so reading by script stopped that day. Then the numbers come from the owner's Studio screenshots. Never work around such a page.
- **Wikimedia** refused more downloads on 27, 29 and 30 December (too many requests).
- YouTube's setting for altered content: No. The description says that the voice is synthetic.
