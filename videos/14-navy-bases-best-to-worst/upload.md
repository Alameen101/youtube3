# Video 14: title, thumbnail, description and upload settings

**Live since 1 January 2027, 23:00 UTC** (2 January, 12:00 AM for the owner, one day earlier than planned): https://youtu.be/lslaWWshUJ4. It is the first file, without the TV help.

| Age | Views | Shown | Clicks | Watched | New subscribers |
|---|---|---|---|---|---|
| 4 h 46 min (Studio) | 88 | 391 times | 6.1% | 3.9 hours | 0 |

391 showings at 6.1% are only about 24 clicks; most of the other views started in another way. YouTube says itself that the click rate of the first hours is often too high ([YouTube Help](https://support.google.com/youtube/answer/16767369?hl=en)). Same age, earlier videos: Video 10 10 views after 7 hours, Video 11 732 after 6½, Video 12 71 after 5½, Video 13 338 after 7½. That it came one day after Video 13 is not the reason: on 133 small channels, videos one day and two days after the last one did the same (0.92 and 0.88 times the channel's middle), and YouTube finds no link either ([YouTube Help](https://support.google.com/youtube/answer/141805?hl=en)).

## File
- `Video14_10_Navy_Bases_final.mp4`: 11:55, 1920×1080, 24 fps.
- **Second file, 2 January 2027: `Video14_with_TV_help.mp4`.** The same video with one thing more: at the subscribe ask (0:58 to 1:06) and on the end card (from 11:36) a small stamp with a TV remote says "On a TV? Press ▲ then Subscribe". 73% of our hours are watched on a TV, where the Subscribe button is hidden. Voice, sound, length, subtitles and chapters are the same. Code: `edit/tv14.py`. It came too late: the first file was already online. So the TV help starts with Video 15, and this file must not go online as a second copy.
- Subtitles: `subtitles.en.srt`. Chapters: `chapters.txt`.
- Every moving picture of bases, ships, planes and people is real film from the U.S. National Archives. No AI images. No scene from Videos 1 to 13 was used again.
- New in this video: ten big-letter postcards on a table, made by us. The film plays inside the letters and opens to the full picture. A barometer falls with every base. On the back of every card stands a short joke for Mom.

## Title

**10 Navy Bases That Kept You Out of Vietnam, Ranked Best to Worst (Real Footage)**

## Thumbnail
**2 January 2027: the live picture stays for now** (6.1% clicks, more than Video 10's 4.9%; YouTube also advises [not to change what already works](https://support.google.com/youtube/answer/16559651?hl=en)). The spare is ready: **`thumbnail/thumbnail_video14_SPARE_hawaiian_shirt.jpg`** (picture from ChatGPT with `thumbnail/ChatGPT thumbnail prompt - video 14.txt`, words YOU ASKED FOR HAWAII put on with `edit/thumb14b.py`, layout "stack"). **Rule: at 24 hours (2 January, about 23:00 UTC) under 5% clicks: swap. 5% or more: the live one stays.** With a swap the description changes too: take out ", also on the thumbnail (Waikiki 1966, Adak 1943)" and add "The picture on the thumbnail was made with AI." A new picture alone does not make a video big: on Video 12 it lifted the clicks from 2.7% to 4.8%, and the video still has fewer than 900 views after two days.

**`thumbnail/thumbnail_video14_USE_THIS.jpg`** (1920×1080, made with `edit/thumb14.py`). Words: YOU ASKED / YOU GOT, with NO. 1 and NO. 10. All real film: left a dancer of the hula show at Waikiki, December 1966 (reel 428-NPC-37718 at 2:58), right a man in a parka on Adak, Alaska, from behind, 1943 (reel 18-CS-53 at 8:28). Only light, colour and sharpness were changed; on the right the dust in the sky and a small pole on the hill were taken out of the background.

Why: every sailor asked for Hawaii. One look at the two halves tells the joke, and the name of number ten stays open until the end. Looked at in phone size next to Videos 10 and 13: both halves and all four words can be read.

## Description (paste as is)

```
One year on dry land. No ship. No Vietnam. Would you take it? In the 1960s thousands of sailors got orders to a base instead of a ship. Some got palm trees. One got an island with a forest of sixteen trees. Here are ten of those bases, ranked from best to worst, shown with real film from the U.S. National Archives.

What was your first base, or your dad's? And what did the first card home say? Tell us below.

For your own years in the Navy: "My Navy Years", a memory book to fill in. 48 pages, more than 240 questions only a sailor can answer. It's a PDF you print yourself: https://whop.com/steel-and-strategy/my-navy-years-pdf

Chapters
0:00 The place with no name
1:08 1. Hawaii
2:01 2. Rota
2:41 3. Naples
3:23 4. Key West
4:02 5. Norfolk
5:37 6. Subic Bay
6:22 7. China Lake
7:13 8. Midway
8:32 9. Argentia
9:19 10. The place with no name

Next: 7 Worst Navy Ships You Could Get If You Joined to Beat the Vietnam Draft: https://youtu.be/4t8BHAVz9qs

The ranking is ours. If we put your base in the wrong place, correct us. The cards to Mom are our jokes, not real mail.

Film (U.S. National Archives, catalog.archives.gov/id/ + number)
• Hawaii: hula show at Waikiki, 1966 (85523), Honolulu airport, 1969 (32670)
• Rota: charity carnival, 1965 (84630)
• Naples: Fourth of July, 1965 (84497), the city and Vesuvius, 1967 (85769)
• Key West: President Kennedy's visit, 1962 (83701)
• Norfolk: Apollo 7 comes home on USS Essex, 1968 (86825)
• Subic Bay and Cubi Point: 1964 (83987), 1965 (84469), 1966 (85387), destroyers at Yokosuka, 1966 (85272)
• China Lake: President Kennedy's visit, 1963 (87961), a Crusader on USS Oriskany, 1966 (85461)
• Midway: the birds, 1945 (80066), Nixon's visit, 1969 (87299)
• Argentia: patrol squadron VP-7, 1960 (83263)
• Adak: 1943 (2954, 78850)
• Vietnam: river patrol, 1967 (86672). San Diego, 1968 (86353)
Photos of Adak: DN-ST-83-11426, DN-ST-88-03610, 022-DP-01223

Sources
• Tom's story, in his own words: https://www.orneveien.org/adak/contributors/tom_teliczan.htm
• "The best tour of duty": http://www.orneveien.org/adak/contributors/charlesgant.htm
• Sixteen trees: https://stationhypo.com/2025/10/26/life-at-navcomsta-adak-alaska-1953-1954/
• Rota's flag: U.S. Navy, "Old Glory flies high above Naval Station Rota"
• Truman in Key West: https://www.trumanlittlewhitehouse.org/key-west/former-president-truman-visits
• The sign on the lawn: https://www.snopes.com/fact-check/keep-off-the-grass/
• Cubi Point: Seabee Museum, "They Moved a Mountain"
• China Lake: Naval History, December 1998. Argentia: Naval History, April 1994
• The birds of Midway: The Condor, 1958. Wisdom: U.S. Fish and Wildlife Service
• Nixon on Midway: https://www.nixonlibrary.gov/research/almanac/june-8-1969
• "Relative undesirability": Navy manual, MILPERSMAN 1306-102
• The old chief and his son in Key West, and the base in Asmara: two of our viewers, in the comments

How this video was made
Script researched and written by Steel and Strategy. Narration is a synthetic voice. The film is shown without its sound; the sound effects and the short old tunes were made for this video. The postcards, the table, the mailbox, the map and the little forest are our own drawings. All film and photos are real U.S. government pictures, also on the thumbnail (Waikiki 1966, Adak 1943).

#Navy #NavyVeterans #History
```

## Upload settings (YouTube Studio)

| Setting | Value |
|---|---|
| Visibility | Schedule: the night from 2 to 3 January 2027, 23:00 UTC (midnight the owner's time) |
| Audience | **No, it's not made for kids** |
| Category | Education |
| **AI use** ("Altered or synthetic content") | **No.** Film and photos are real, nobody real is shown doing or saying something that they didn't. The postcards, the mailbox and the map are drawings and say so. The voice is named in the description |
| **Paid promotion** | **Leave it empty.** YouTube asks for it when a brand partner gives you something for it ([YouTube's policy](https://support.google.com/youtube/answer/17596007?hl=en)). This is our own book, and the voice says so: "We made a book for that" |
| Language | English |
| Captions | Upload `subtitles.en.srt`: Subtitles → English → Upload file → With timing |
| Tags | US Navy bases, Navy shore duty, Adak Alaska, Adak National Forest, Midway Island, gooney birds, Rota Spain, Naples Italy, Key West, Norfolk, Subic Bay, Cubi Point, China Lake, Argentia Newfoundland, Hawaii, 1960s Navy, Vietnam draft, Navy veterans, Vietnam veterans, sea stories, Navy history, real footage |
| Comments | On; hold potentially inappropriate comments for review |
| **Pinned comment** | see below |
| End screen | Last 20 seconds: "Import from video → Video 13", then save. It brings both parts to the right places: the video box sits on the big stamp, Subscribe in the postmark. The box shows Video 10, "7 Worst Places the Navy Sent You", and that fits the last words: "If you got very different orders, we've got those, too. Right here." The newer Video 13 is linked in the description |
| Playlist | "The 1960s Navy (Real Footage)" |

## Pinned comment

```
What was your first base, or your dad's? The name and the year. And what did the first card home say? If we left yours out, or put it in the wrong place, tell us.

For your family: we made "My Navy Years", a memory book with more than 240 questions only a sailor can answer. It's a PDF you print yourself: https://whop.com/steel-and-strategy/my-navy-years-pdf
```

## After it is live
- Answer every comment in the first two days. Write down every base and year from the comments (no names of viewers).
- After two days: clicks and average view against Video 10 (4.9%, 4:30), Video 12 (4.8%, 4:47) and Video 13 (5.4%, 5:04 on the first day), new subscribers per 1,000 views, and the watch graph where the subscribe ask and the book are.
