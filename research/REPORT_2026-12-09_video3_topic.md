# Video 3: topic research

Report to the owner, 9 December 2026. Nothing has been produced yet. This report only weighs the candidates.

## How the candidates were chosen

The candidates come from the research, not from guesses:
- the first ten ideas in `CHANNEL_BRIEF.md` section 7, picked from the 3 December measurement of 3,240 channels;
- three Cold War stories that fit the brief's rules (machines, strategy, espionage, crises that ended without fighting).

Each candidate was then measured or checked on six things:
1. **Interest:** daily reads of its English Wikipedia article over the last 60 days (11 October to 8 December 2026), from Wikipedia's own pageview counter. This is a measured stand-in for how many people look the subject up. It is not YouTube demand.
2. **Trend:** the last 14 days compared with the 46 days before.
3. **Title family:** the brief's measured share of small-channel videos in that family that passed 10,000 views.
4. **Sources:** at least two reliable or official sources for the core facts, and whether real archive pictures exist.
5. **Variety:** video 1 was a 46-year overview; video 2 was a machine tour. YouTube's monetization policy penalises videos that "feel interchangeable", so video 3 should be a different kind of story.
6. **Fit with animated maps** (the new style we discussed).

**Not measured: YouTube itself.** I could not measure how many recent videos exist on each topic, or how many views they got. This session cannot read YouTube pages, no YouTube API key is saved, and web search returned only marketing blogs with no measured figures. This is the biggest gap; see "To close the gap" at the end.

## Interest: Wikipedia daily readers

| Article | Per day, 60 days | Last 14 days vs before |
|---|---|---|
| Cold War | 3,810 | −3% |
| Lockheed SR-71 Blackbird (video 2) | 3,516 | −30% (one-day peak of 17,381 on 23 Oct) |
| Boeing B-52 Stratofortress | 2,283 | 0% |
| Tsar Bomba | 2,257 | −12% |
| Berlin Wall | 2,236 | not checked |
| **Cuban Missile Crisis** | **1,935** | −16% (October anniversary peak) |
| Lockheed U-2 | 1,714 | not checked |
| Aircraft carrier | 1,331 | not checked |
| **Mikoyan-Gurevich MiG-25** | **1,185** | −7% |
| Cambridge Five | 1,034 | not checked |
| Korean Air Lines Flight 007 | 998 | avoid list (disaster) |
| Kursk submarine disaster | 983 | avoid list (disaster) |
| Sputnik 1 | 917 | not checked |
| Typhoon-class submarine | 890 | +5% |
| Stanislav Petrov | 707 | −3% |
| **Able Archer 83** | **706** | −55% (peak 3,304 on 23 Oct) |
| Space Race | 611 | not checked |
| Project Azorian | 563 | −32% (peak 6,839 on 9 Nov) |
| Battle of the Atlantic | 546 | not checked |
| Berlin Blockade (Berlin Airlift) | 452 | −1% |
| 1960 U-2 incident | 448 | not checked |
| Viktor Belenko (MiG-25 defector) | 261 | **+23%** |

What this shows:
- **The SR-71 choice for video 2 is backed by the data.** It is the most-read machine on the list.
- **The Berlin Airlift (brief idea 2) draws the least interest** of the brief's Cold War ideas: about a quarter of the Cuban Missile Crisis.
- **The B-52 and Tsar Bomba draw the most interest after the SR-71,** but both are machine tours like video 2, so they don't suit the next slot.

## Shortlist

| | 1. Cuban Missile Crisis, day by day | 2. The MiG-25 defection | 3. The 1983 war scare (Able Archer) |
|---|---|---|---|
| In the brief's measured list | Yes, idea 4 | Yes, idea 6 | No (new) |
| Interest (Wikipedia per day) | 1,935 | 1,185 + 261 (Belenko, rising 23%) | 706 + 707 (Petrov) |
| Kind of story | Crisis told day by day: different from videos 1 and 2 | Defection and intelligence story about a jet: different structure from video 2, similar subject | Crisis that ended without fighting |
| Title family (brief, share past 10,000 views) | Day-by-day crisis: the biggest benchmark hit (799,000 views, "Six Day War Explained (Day by Day)") | "Inside"/"what they found" family: 18.9% | Other side's view: 18% |
| Official sources | Many: National Archives, JFK Library, State Department Office of the Historian, CIA | CIA reading room ("Bonanza or Bust?", November 1976; museum items), Ford Library (DIA exploitation report, 24 September 1976, mostly redacted), plus Wikipedia | 1990 PFIAB report "The Soviet 'War Scare'" (declassified 2015, on archives.gov), State Department FRUS, CIA |
| Real archive pictures | **Yes:** the October 1962 U-2 reconnaissance photos (National Archives and JFK Library; check the rights note on each) | Few; the event photos are mostly Japanese press | Few |
| Animated-map fit | Excellent: missile ranges, the blockade line, ships turning back | Good: the flight from the Soviet Far East to Hakodate | Good: NATO and Warsaw Pact Europe |
| Avoid-list risk | Low (ended without war) | Very low | Medium: the story includes the KAL 007 shootdown (269 dead), which would have to be mentioned |
| Overlap with our videos | Video 1 covers it in about 2 minutes | It links naturally to video 2: a Soviet jet with a similar Mach 3 reputation | None |
| Biggest unknown | **Competition:** probably the most-covered Cold War crisis on YouTube | Image sourcing; whether the MiG-25 was built to counter US Mach 3 aircraft needs two sources before we use it | Lower search interest |

## Recommendation

**First choice: the Cuban Missile Crisis, told day by day (16 to 28 October 1962).**
- It has the most reader interest of any story-type candidate.
- The day-by-day format produced the niche's biggest measured hit.
- It has the best sources and real archive photographs, as the brief prefers.
- It suits the animated-map style best.

**Second choice: the MiG-25 defection.** Interest in Belenko is rising, the sources are official, and it has no violence. It would also send viewers between video 2 and video 3.

**The research does not settle one question: how crowded the Cuban Missile Crisis is on YouTube right now.** If it is saturated, the MiG-25 becomes the better pick.

## To close the gap

Measuring YouTube needs a YouTube Data API key; this is step 2 of the brief's "Start here" list. The key is free within the daily quota.
1. Create the key in Google Cloud Console (APIs & Services → enable "YouTube Data API v3" → Credentials → API key).
2. Add it in Claude Code settings as a network secret on the "youtube-channels" environment, for host `www.googleapis.com`, header `X-Goog-Api-Key`. Do not paste the key into the chat.
3. I then measure, for each of the three candidates, the videos from the last 90 days: views, channel sizes and upload dates. That shows which topics are crowded and which are open.

## Sources read

- Wikipedia pageview counts through `en.wikipedia.org/w/api.php` (prop=pageviews, 60 days), 9 December 2026
- [CIA reading room, "Bonanza or Bust?"](https://www.cia.gov/readingroom/node/2070693); [CIA museum, Belenko identity document](https://cia.gov/legacy/museum/artifact/former-soviet-pilot-viktor-belenkos-military-identity-document/)
- [Ford Library, DIA MiG-25 exploitation report](https://www.fordlibrarymuseum.gov/library/document/0324/1553702.pdf)
- [archives.gov, PFIAB "The Soviet 'War Scare'" (ISCAP release)](https://www.archives.gov/files/declassification/iscap/pdf/2013-015-doc1.pdf); [FRUS 1981–88 vol. IV, editorial note 135](https://history.state.gov/historicaldocuments/frus1981-88v04/d135)
- [National Archives, Milestone Documents: aerial photograph of missiles in Cuba](https://www.archives.gov/milestone-documents/aerial-photograph-of-missiles-in-cuba); [JFK Library artifacts, Cuban Missile Crisis](https://jfk.artifacts.archives.gov/collections/13194/cuban-missile-crisis-october-1628-1962/objects/images)
- Web searches for recent YouTube coverage: no measured view counts found, only blogs such as [Glock Media](https://www.glockmedia.com/Glock-Media-Blog/faceless-youtube-niches-breaking-out-november-2026) and [CTRmaxxing](https://ctrmaxxing.com/blog/best-faceless-history-niches)

## Update, same day: competition check without an API key

Method: web search limited to youtube.com, one search per candidate, top 10 results each. This shows which videos exist. It does **not** show view counts, upload dates or channel sizes, so it cannot say how crowded a topic is in numbers.

| Candidate | What already exists (top 10 search results) | Reading |
|---|---|---|
| Cuban Missile Crisis, day by day | A "Cuban Missile Crisis Day by Day" playlist (and an older version of it), a US Navy documentary "13 Days That Almost Ended the World", several "13 Days" explainers, a Spanish day-by-day video | Crowded with "13 days" and day-by-day versions; the day-by-day angle is **not** new |
| MiG-25 defection | At least 8 English videos, including "The Jet That Terrified The Pentagon (Until They Opened It)", "Soviet Command Was Horrified When Their Top Pilot Defected…", "The Pilot Who Stole a Secret Soviet Fighter Jet" | Crowded, and one title takes almost exactly the brief's angle ("what America found inside") |
| Able Archer 83 | At least 8 videos, including "The Week the World Nearly Went Nuclear" and "The NATO Exercise That Nearly Started Nuclear War" | Covered, but less than the other two |

Niche level (TubeMind's public "War" niche page, data as of 9 December 2026, built from the YouTube Data API): verdict "Enter now", score 71/100; 26 channels under 10,000 subscribers had a video at 5× their usual views in the last 30 days; winning videos run about 28 minutes. This is the whole war niche, not our three topics.

**Conclusion so far:** all three topics are already covered on YouTube, and none is open ground. Which one is *less* crowded per view of demand still needs numbers. Two ways to get them:
1. **Quick, no setup:** the owner types each topic into TubeMind's free niche checker (tubemind.io/tools/niche-checker; 20 free previews a day, no account) in a browser and sends screenshots.
2. **Full:** a YouTube Data API key, as above.

## Update: TubeMind results sent by the owner (9 December 2026)

**Niche finder, "Cuban Missile Crisis", last 90 days, all languages, any size:**
- 13 videos from 13 channels in TubeMind's index;
- typical views 1,300 (average 45,000);
- breakouts 0% (no video at 2× its channel's usual or more);
- 69% from channels under 50,000 subscribers; Shorts 31%; long videos average 22:44;
- uploads +225% against the 90 days before (the October anniversary);
- TubeMind's verdict: "low data";
- best: "The ENTIRE History of the Cuban Missile Crisis in 11 Minutes" (Archive in Minutes, 29,000 subscribers, 63,000 views, 1.3×).

**Channel pages:**
- **Forks of War:** 59 days old, 2,300 subscribers, 18 uploads, typical video 5,700 views. Its hits are all "What if" videos about real decisions:
  - "What If Hitler Had Listened to His Generals?": 354,000 views (66.8×)
  - "…Listened to Rommel?": 203,000 (38.4×)
  - "…Never Invaded the Soviet Union?": 68,000 (12.8×)
  - Its newest uploads are below its usual.
- **Rewind X:** 46 days old, 658 subscribers, typical video 714 views. Map-heavy "How America…" battle videos; best 5,200 views.
- **The Black Dossier:** 1,900 subscribers, typical video 11 views. "The Spy Who Helped Kennedy Through the Cuban Missile Crisis": 16 views.

**Channel search, "Able Archer":** no channel in the index. Live searches used up for the day.

**Reading so far:**
- A plain Cuban Missile Crisis video shows no breakout signal.
- The "What if" format about real decisions is breaking out on a new channel (one channel only, so treat it as a signal).
- Candidate angle to test: what would have happened if Kennedy had followed his military chiefs. It would be sourced from the JFK Library recordings, declassified documents and later Soviet disclosures, and kept non-graphic.

**Still to run** (free niche finder, tubemind.io/tools/youtube-niche-explorer): "MiG-25", "Able Archer", "Cuban Missile Crisis what if".
