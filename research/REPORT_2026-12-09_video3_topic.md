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

## Update 2: the "what if" angle checked (9 December 2026, evening)

### Interest in the articles around the crisis (Wikipedia, per day, last 60 days)

| Article | Per day | Last 14 days vs before | Peak |
|---|---|---|---|
| Bay of Pigs Invasion | 1,653 | **+3%** (no anniversary dip) | 2,315 on 2 Dec |
| Vasily Arkhipov (the B-59 submarine officer) | 699 | −27% | 3,570 on 27 Oct |
| Curtis LeMay (Air Force chief who pushed to attack) | 643 | −4% | 885 |
| Operation Northwoods | 632 | −21% | 2,104 |
| Nuclear warfare | 512 | −29% | 1,386 |
| Thirteen Days (film) | 461 | −25% | 1,310 |
| Rudolf Anderson (U-2 pilot shot down, 27 Oct) | 208 | −32% | 1,310 on 27 Oct |
| Operation Mongoose | 195 | +11% | 315 |
| Soviet submarine B-59 | 176 | −15% | 565 on 27 Oct |
| Operation Anadyr / EXCOMM | 34 / 33 | — | — |

Reading: the people in the story (Arkhipov, LeMay) draw real interest on their own, and both peak on 27 October, the most dangerous day. The Bay of Pigs holds steady with no anniversary behind it. However, it was a battle with deaths, so it falls outside the brief's "crises that ended without fighting" rule. It is noted here, not proposed.

### Competition for "what if" on YouTube (youtube.com search, top 10)

- "What if Kennedy invaded Cuba": two Shorts ("What If Kennedy Had Invaded Cuba?", "What If the Cuban Missile Crisis Went Nuclear?"). Long videos: "What if the Cuban Missile Crisis led to war?" and "What if the Cuban Missile Crisis Went Nuclear?". The rest are plain history and lectures.
- "What if the Cold War turned hot": at least 6 long videos, mostly full World War III fantasies.

Reading: the "what if" title on this crisis already exists, but the videos found are pure speculation ("went nuclear"). None of the titles promises the **documented** version: what the military actually planned, and what we now know was waiting on the island. That gap is our angle.

### Source check for the angle (two sources per fact)

| Fact | Sources | Status |
|---|---|---|
| All the Joint Chiefs pushed for an air strike followed by invasion | State Dept Office of the Historian, Milestones; FRUS 1961–63 vol. XI doc. 34 (NSC meeting, 20 Oct); FRUS supplement doc. 320 (JCS meeting, 16 Oct) | Confirmed |
| The Chiefs' planned strike: 800 sorties | FRUS vol. XI doc. 34; JFK Library copy of the same minutes | One document in two archives. Use it as "the minutes record" |
| The Chiefs wanted to attack no later than 29 October | FRUS supplement doc. 428 (JCS notes, 27 Oct) | Need a second source before use |
| US planners did not know Soviet tactical nuclear weapons were in Cuba; revealed by General Gribkov at the Havana conference, January 1992 | National Security Archive; Wilson Center (CWIHP) | Confirmed |
| 12 Luna short-range missile warheads (about 2 kilotons each) on the island | Wilson Center, Norris "Nuclear Order of Battle" (2012); National Security Archive | Confirmed. **Numbers vary between sources** (9, 12, "about 100" tactical in total). Use "a dozen" and name the source |
| Use needed Khrushchev's personal authorization | Wilson Center; National Security Archive | Confirmed. **Must be said in the video:** it stops the "local generals could fire at will" myth |
| B-59, 27 October: the captain readied a nuclear torpedo; launch did not happen | National Security Archive (Savranskaya); PBS | Confirmed. **Accounts differ on whether Arkhipov talked the captain down.** Say "according to later accounts" and do not invent dialogue |

### Updated reading

1. **A plain Cuban Missile Crisis video:** crowded and showing no breakouts (TubeMind: 0%). Not recommended in that form.
2. **"What if Kennedy had listened to his generals":** a format breaking out on a new channel (Forks of War, 66.8×). Existing versions on this crisis are speculative; ours would rest on declassified documents. It is the strongest option so far, but one channel is only a signal, so confirm it with the niche explorer below.
3. **The MiG-25 and Able Archer:** still waiting on the niche explorer.

**Still to run by the owner** (tubemind.io/tools/youtube-niche-explorer, Last 90 days, All languages, Any size):
- "MiG-25"
- "Able Archer"
- "Cuban Missile Crisis what if"
- add "Arkhipov" (new: the person-led version of the same story)

### Sources read (update 2)

- Wikipedia pageviews API, 60 days to 8 December 2026
- [Office of the Historian, Milestones: Cuban Missile Crisis](https://history.state.gov/milestones/1961-1968/cuban-missile-crisis)
- [FRUS 1961–63 vol. XI, doc. 34, 505th NSC meeting](https://history.state.gov/historicaldocuments/frus1961-63v11/d34); [JFK Library copy](https://microsites.jfklibrary.org/cmc/oct20/doc1.html)
- [FRUS supplement doc. 320, JCS meeting 16 Oct](https://history.state.gov/historicaldocuments/frus1961-63v10-12mSupp/d320); [doc. 428, JCS meetings 27 Oct](https://history.state.gov/historicaldocuments/frus1961-63v10-12mSupp/d428)
- [Wilson Center, Norris, "The Cuban Missile Crisis: A Nuclear Order of Battle"](https://www.wilsoncenter.org/sites/default/files/media/documents/event/2012_10_24_Norris_Cuban_Missile_Crisis_Nuclear_Order_of_Battle.pdf)
- [National Security Archive, "Nuclear Crisis Lasted 59 Days, Not Just 13"](https://nsarchive.gwu.edu/briefing-book-special-exhibit/cuba-cuban-missile-crisis-russia-programs/2022-10-04/cuban-missile)
- [National Security Archive, "The Underwater Cuban Missile Crisis at 60"](https://nsarchive.gwu.edu/briefing-book/russia-programs/2022-10-03/soviet-submarines-nuclear-torpedoes-cuban-missile-crisis); [PBS, "The Man Who Saved the World"](https://www.pbs.org/wnet/secrets/the-man-who-saved-the-world-about-this-episode/871/)
- YouTube search results: [What If Kennedy Had Invaded Cuba? (Short)](https://www.youtube.com/shorts/VJ-o3w4DJbE), [What if the Cuban Missile Crisis led to war?](https://www.youtube.com/watch?v=LEBAErDMmyQ), [What if the Cuban Missile Crisis Went Nuclear?](https://www.youtube.com/watch?v=A6ElfS0a-eY), [What If the Cold War Turned Hot?](https://www.youtube.com/watch?v=ZbutQ-Dvh0c)

## Update 3: niche scores sent by the owner (vidIQ free Niche Finder, 9 December 2026)

The owner ran the four checks in vidIQ's free niche finder instead of TubeMind's. vidIQ's scores are its own modelled estimates out of 100, not measured view counts. They are useful for comparing the four against each other, but not comparable with TubeMind's numbers above.

| Search | Overall | Competition | Growth | Search demand | Related searches (demand) |
|---|---|---|---|---|---|
| **Cuban Missile Crisis what if** | **52** "Mixed but promising" | 58 moderate | **63 steady** | **77 high** | cold war 96, history explained 95 |
| Arkhipov | 52 "Mixed but promising" | 56 moderate | 60 steady | 71 high | history documentary 100, cold war 96 |
| Able Archer | 50 "Mixed but promising" | 53 moderate | 52 steady | 55 moderate | **what if 100**, cold war 96 |
| MiG-25 | 49 "Limited overall potential" | 44 moderate | 41 slower | **28 low** | speed comparison 81, MiG-25 76 |

All four show the same money estimate ($2–5 per 1,000 views, 5/10), so it doesn't separate them. The "channels covering this niche" lists include unrelated channels (for example a welding channel under MiG-25), which suggests vidIQ matches loosely; those lists were not used.

### Decision

1. **MiG-25: dropped for now.** It has the lowest search demand and the slowest growth of the four, and the top title angle is already taken (see Update 1).
2. **"Cuban Missile Crisis what if" scores highest** on search demand and growth. The "what if" phrasing also shows up as a top related search (100) under Able Archer.
3. **Arkhipov scores almost the same** and is the same story: the B-59 submarine on 27 October. He becomes part of the video, not a separate one.

**Recommendation for video 3: "What if Kennedy had listened to his generals?"** It covers the Cuban Missile Crisis through the documented plan of the Joint Chiefs (air strike, then invasion). It then shows what we now know was waiting: Soviet short-range nuclear weapons that the US didn't know about until 1992, and the B-59 submarine with its nuclear torpedo. It is built only from declassified records and keeps to the cautions in the source table in Update 2. The ending: why it didn't happen.

The evidence for it:
- highest vidIQ demand and growth of the four;
- a "what if" breakout on a new channel (Forks of War, 66.8×);
- the plain version of the topic shows no breakouts on TubeMind;
- the existing "what if" videos on this crisis are speculation, while ours rests on documents;
- the topic has the strongest official sources and real archive photographs.

**Second choice:** Able Archer 83 told as a "what if", later.

Production waits for the owner's go-ahead.

## Update 4: back-test of the pick (9 December 2026)

The pick is tested against the measured rules in `CHANNEL_BRIEF.md` (3,240 channels, 3 December) and today's evidence.

| Test | Measured rule or evidence | Result |
|---|---|---|
| Era | Cold War titles pass 10,000 views 12.6% of the time, against 8.3% for WWII | Pass |
| Demand | Wikipedia 1,935 readers a day; vidIQ search demand 77 (highest of four); Arkhipov and LeMay draw readers on their own | Pass |
| Plain version of the topic | TubeMind: 13 recent videos, 0% breakouts, typical 1,300 views | **Fail for a plain telling.** The angle is required |
| Format | "What if" about a real decision: Forks of War 66.8×, 38.4×, 12.8× | Pass, but one channel only, and its newest uploads are below its usual. **Weak evidence** |
| Title family | "What if" is not measured in the brief. "The other side's view" is measured at 18% (twice the 9.2% average), only with declassified sources | **Use the other side's view as the main frame:** what the Soviets had waiting. Sources exist (Gribkov 1992, the B-59 accounts, Soviet order of battle) |
| Unique angle | New search found **"The Real Reason JFK Refused His Generals' Plan to Invade Cuba"**: the same premise, told from the US side | The US-side "generals" premise is **taken**. Our difference must be the Soviet side. The title must not reuse "refused his generals" wording (rule 7) |
| Opening word | Titles opening with "Why" pass 5.8% | Avoid "Why" |
| Length | 15–25 minutes pass 10,000 views 12–13% of the time; under 15 minutes, 2.2% | **Videos 1 and 2 were about 10 minutes.** Video 3 must be **18–24 minutes** (about 2,800–3,600 words) |
| Avoid list | Crises that ended without fighting; non-graphic | Pass, as long as there are **no images of nuclear destruction**. The "what if" stays on plans and decisions, not on imagined casualties |
| Sources | Two per fact | Pass (Update 2 table, with its three cautions) |

**Not tested:**
- view counts of the existing similar videos (needs a YouTube Data API key);
- a 10-year Wikipedia trend (the long-range pageview service, wikimedia.org, is not on this environment's allowed hosts; not worked around).

### Verdict

**Video 3 passes the back-test on three conditions:**
1. Frame it as the other side's view: what the Soviet forces had waiting if the invasion the Joint Chiefs wanted had gone ahead.
2. 18–24 minutes long.
3. A title that is new wording, searched before use.

**Working title options (to be searched again before publishing):**
- "What Was Waiting in Cuba If Kennedy Had Invaded"
- "The Invasion Kennedy Turned Down, and What the Soviets Had Waiting"
- "What the Soviet Army in Cuba Was Ready to Do in October 1962"

### Sources (update 4)

- `CHANNEL_BRIEF.md` sections 5 and 9
- [The Real Reason JFK Refused His Generals' Plan to Invade Cuba (YouTube)](https://www.youtube.com/watch?v=SVBXpSfYhrE)
- [The Soviet Submarine that Saved the World… (YouTube)](https://www.youtube.com/watch?v=Jz4l2sydd4E)
- [The 40,000-Man Soviet Army That Vanished… (YouTube)](https://www.youtube.com/watch?v=Gu6ytqCuHKs)
