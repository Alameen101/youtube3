# Military history demand, December 2026: Wikipedia readership as a proxy

Measured 14 December 2026. Data: Wikimedia REST API (user-agent "history-research-script/1.0"). Per-article series are daily **user** (non-bot) views on English Wikipedia. Three batches are merged: series ending **13 Dec** (downloaded today), series ending **12 Dec** (downloaded 13 Dec for the video 5 research), and series ending **9 Dec** (downloaded 10 Dec for the video 4 research). The "Data to" column gives the end date, and every window below is counted back from that date. Raw files are in the scratchpad (`milhist/dl_1214/`, `v5research/dl/`, `v4/`).

Definitions: "Last 14 d" = average per day over the last 14 days of the series; "Prev 46 d" = the 46 days before that; "12 mo" = the last 365 days; "base" = 1 Mar–31 Oct 2026 average (normal, non-holiday level); "÷ base" = that period's average divided by the base; "median 15 Dec–10 Jan ÷ median base" = the same comparison using medians, so a single one-day spike can't drive it.

## Q1. Which military-history articles appear in Wikipedia's daily top-1000 lists (late Nov to 13 Dec 2026), and why?

### Takeaway
On the 8 days sampled, almost no Cold War machine or espionage article reached the top 1,000. The cut-off was about 7,500–8,500 views a day. What did appear came from three sources: a new WWII film (Netflix's *The Mosquito Bowl*), the 85th anniversary of Pearl Harbor, and news events. The news included the Army's 5 Dec firing-squad execution of Nidal Hasan, the Army–Navy Game, and current wars, all of which are excluded categories. The broad WWII "hub" pages were on all 8 days: World War II, Adolf Hitler, Stalin and JFK.

### Cited Findings
Days sampled (top endpoint, en.wikipedia, all-access): 22 Nov, 26 Nov, 5 Dec, 7 Dec, 9 Dec, 11 Dec, 12 Dec and 13 Dec 2026 — [Wikimedia top endpoint](https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/2026/12/13). 29 Nov and 2 Dec returned HTTP 429 twice and are **not measured**. Each list shows rank/views per day.

**Film-driven (WWII):**
- *The Mosquito Bowl* (film article): rank 36 / 65,116 on 26 Nov; 139 / 25,814 on 5 Dec; 443 / 13,170 on 13 Dec. It is still in the top 500 nearly three weeks after its Netflix release — [Wikimedia top](https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/2026/11/26). Related pages on 26 Nov: Mosquito Bowl (the 1944 game) 155 / 23,522; Tony Butkovich 79 / 38,997; Dave Schreiner 164 / 22,718; Battle of Okinawa 596 / 10,089; Battle of Tarawa 685 / 9,333.
- Why: Peter Berg's Netflix film about the Marines' Christmas Eve 1944 football game on Guadalcanal. It played in select theatres from 30 Oct and went on Netflix on 25 Nov — [Netflix Tudum](https://www.netflix.com/tudum/articles/the-mosquito-bowl). It reportedly topped Netflix's US film chart ([IBTimes](https://www.ibtimes.co.uk/mosquito-bowl-tops-netflix-us-film-chart-1835795)). Within months, 15 of the 65 players had been killed ([History.co.uk](https://www.history.co.uk/articles/the-mosquito-bowl-marines-american-football)); Netflix gives 14 of 64 (per IBTimes). Reviews were mixed to negative ([Fandomwire](https://fandomwire.com/the-mosquito-bowl-ending-explained/)).
- *Godzilla Minus Zero* (film): rank 65 / 46,105 on 22 Nov and in the top 650 every sampled day. It's a sequel to *Godzilla Minus One* (set in post-war Japan). Fiction, so it shows WWII-adjacent interest only indirectly.

**Anniversary-driven:**
- Attack on Pearl Harbor: rank 41 / 49,684 on 7 Dec; 612 / 9,420 on 9 Dec. National Pearl Harbor Remembrance Day: 61 / 37,770 on 7 Dec. USS Arizona: 823 / 8,313 on 7 Dec — [Wikimedia top 7 Dec](https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/2026/12/07).
- Why: the 85th anniversary, with ceremonies at Pearl Harbor, the WWII Memorial and the National WWII Museum. About 10 survivors remain ([WAFB/AP](https://www.wafb.com/2026/12/07/americans-observe-85th-anniversary-pearl-harbor-attack-that-thrust-us-into-wwii/?outputType=amp); [KTVU](https://www.ktvu.com/news/pearl-harbor-attack-remembered-85-years-after-a-date-which-will-live-infamy)).
- John F. Kennedy: rank 143 / 28,883 on 22 Nov (assassination anniversary); Assassination of JFK: 284 / 17,860 on 22 Nov.

**Always present (hub pages, all 8 days):** World War II, rank 143–382 (14,662–21,353 a day); Adolf Hitler, rank 209–450 (12,990–16,577); Joseph Stalin, rank 728–959 (7,521–9,274); John F. Kennedy, rank 143–604. Dwight D. Eisenhower was in the top 1,000 on 6 days (rank 528–906). Winston Churchill on 5 days. Soviet Union on 5 days — [Wikimedia top](https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/2026/12/09).

**D-Day film:** *Pressure* (2026 film), rank 644 / 9,983 on 5 Dec. It stars Brendan Fraser as Eisenhower and opens with Exercise Tiger. Netflix is reported to have added it on 30 Nov 2026 ([FandomWire](https://fandomwire.com/brendan-fraser-saving-private-ryan-rival-pressure-netflix/); single source). Peacock carried it from 24 Jul 2026 ([Peacock](https://www.peacocktv.com/blog/pressure-streaming-on-peacock-everything-to-know)). Its US cinema release was 29 May 2026 ([Deseret News](https://www.deseret.com/entertainment/2026/05/25/pressure-demonstrates-the-high-stakes-and-need-for-good-weather-on-d-day/)).

**Spy TV:** *Slow Horses* was on all 8 days (rank 242–459, 12,337–19,645). Fiona Shaw ranked 357 / 14,366 on 5 Dec. The BBC's Cold War spy drama *Honey* (MI6 in East Berlin, 1982) began on BBC One on 14 November 2026 ([The Review Geek](https://www.thereviewgeek.com/news-honeyreleasedate/); [The Week review](https://theweek.com/culture-life/tv-radio/honey-killing-eve-prequel-review)). The link from Fiona Shaw's spike to *Honey* is an inference (her Killing Eve character is reported to be central to it).

**News-driven, flagged (violence or current events):**
- 5 Dec: Execution by firing squad, rank 32 / 62,732; M110 Semi-Automatic Sniper System, 55 / 46,252; Eddie Slovik (the only US soldier executed for desertion in WWII), 97 / 31,849; Nidal Hasan, 4 / 525,694; 2009 Fort Hood shooting, 11 / 122,878. Why: the US Army executed Fort Hood gunman Nidal Hasan by firing squad on 5 Dec 2026. It was the military's first firing-squad execution since 1945 ([Al Jazeera](https://www.aljazeera.com/news/2026/12/5/us-executes-fort-hood-gunman-nidal-hasan-by-firing-squad); [Army.mil](https://www.army.mil/article/297291)). The M110 link is inferred from the same-day timing and not verified. **Flag: graphic violence or current news.** The Eddie Slovik story (execution approved 23 Dec 1944, carried out 31 Jan 1945 — [HISTORY.com](https://www.history.com/this-day-in-history/december-23/the-execution-of-eddie-slovik-is-authorized)) is a WWII history topic, but it centres on an execution.
- Army–Navy Game: 37 / 57,403 on 12 Dec (sport, not history).
- *Maatrubhumi: May War Rest in Peace*: rank 5 / 218,221 on 5 Dec, then in the top 50 every day to 13 Dec. It's Salman Khan's film about the 2020 India–China Galwan clash ([Gulf News](https://gulfnews.com/entertainment/why-salman-khans-war-film-battle-of-galwan-has-a-new-name-maatrubhumi-may-war-rest-in-peace-and-release-date-1.500476182)). **Flag: recent conflict.**
- Current conflicts (**excluded**): 2026 Iran war (all 8 days, rank 335–572); Russian corvette Merkury (40 / 61,753 on 22 Nov); Steregushchiy-class corvette (131); 2026 US F-15E rescue operation in Iran (679); Russo-Ukrainian war (rank ~900).
- Mass-casualty anniversaries (**excluded**): Nanjing Massacre 475 / 12,668 on 13 Dec; Bombing of Wieluń 245 / 18,286 on 13 Dec (cause not found).

**Other WWII and Cold War names, cause not established:** Lavrentiy Beria 219 / 21,247 (22 Nov); Hermann Göring Collection 218 / 21,274 (22 Nov); Mao Anying (Mao's son, killed in the Korean War) 159 / 19,993 (9 Dec); Benito Mussolini 183 / 19,946 (7 Dec); Turochamp (Alan Turing's 1948 chess program) 241 / 18,182 (11 Dec, probably linked to the World Chess Championship articles ranking the same week); *Clear and Present Danger* 64 / 42,624 (11 Dec); 4th Infantry Division (United States) 299 / 15,475 (12 Dec).

### Inferences
- A small channel's topics won't come from the top-1000 list directly. The Cold War machines (SR-71, B-52, Typhoon) and spy articles get 500–3,000 a day, far below the ~8,000 cut-off. The list is useful for spotting **film, TV and anniversary hooks**, not for ranking niche topics.
- The strongest clean "right now" hook is **The Mosquito Bowl**: a Netflix WWII film, in the top 500 for 18+ days, with a Christmas Eve 1944 setting. Its subject ends in the Okinawa deaths (half-flag).
- A plausible second hook is Cold War spy drama on TV (*Slow Horses*, *Honey*), but that link is indirect.

### Gaps
- Top lists for 29 Nov and 2 Dec weren't measured (HTTP 429 twice each).
- Spike causes not found: Bombing of Wieluń, Beria, Göring Collection, Mao Anying, Mussolini, 4th Infantry Division, *Clear and Present Danger*.
- The top endpoint's views are not per-country, so these numbers can't be split by English-speaking country.

## Q2. Candidate list: current level, 12-month level and last winter's seasonal pattern

### Takeaway
By current daily readership (last 14 days), the biggest clean (non-flagged) candidates are Alan Turing (5,515), Cold War (3,794), Concorde (2,902), Dissolution of the Soviet Union (2,645), SR-71 (2,574), B-52 (2,358) and Berlin Wall (2,026). The espionage leaders are Robert Hanssen (1,669) and Kim Philby (1,536). Most Cold War machines sit at 250–1,700 a day. Most articles read 10–40% below the same two weeks of 2025. That matches a site-wide fall in Wikipedia human traffic, so compare articles with each other, not with last year.

### Cited Findings
Source for every number in the table: Wikimedia per-article API, e.g. [NORAD Tracks Santa daily](https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/NORAD_Tracks_Santa/daily/20251101/20261213); [Battle of the Bulge daily](https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/Battle_of_the_Bulge/daily/20251101/20261213). Sorted by the last 14 days. "Note" gives the avoid-list flag.

| Article | Data to | Last 14 d (per day) | Prev 46 d (per day) | Change | 12 mo (per day) | Mar–Oct 2026 base | Dec 2025 ÷ base | 15–31 Dec 2025 ÷ base | Jan 2026 ÷ base | Feb 2026 ÷ base | Median 15 Dec–10 Jan ÷ median base | Peak day Dec 2025–Feb 2026 | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Attack on Pearl Harbor | 13 Dec | 11,245 | 4,295 | +162% | 6,212 | 6,408 | 1.48 | 0.86 | 0.85 | 0.81 | 1.09 | 64,055 on 7 Dec 2025 | Mass-casualty attack (flag) |
| Mosquito Bowl | 13 Dec | 7,976 | 4,624 | +72% | 1,150 | 638 | 0.04 | 0.04 | 0.1 | 0.12 | 0.23 | 233 on 23 Jan 2026 | Players later killed at Okinawa (flag: partly) |
| Alan Turing | 13 Dec | 5,515 | 5,590 | -1% | 5,852 | 5,978 | 0.93 | 0.94 | 1.04 | 0.89 | 1.07 | 11,129 on 28 Dec 2025 |  |
| Normandy landings | 13 Dec | 5,463 | 3,565 | +53% | 5,386 | 6,007 | 0.65 | 0.6 | 0.7 | 0.71 | 0.82 | 8,641 on 20 Feb 2026 | Mass-casualty battle (flag) |
| Cold War | 09 Dec | 3,794 | 3,837 | -1% | 4,893 | 4,791 | 1.1 | 1.02 | 1.32 | 1.16 | 1.22 | 7,501 on 7 Jan 2026 |  |
| Battle of the Bulge | 12 Dec | 3,565 | 2,648 | +35% | 3,296 | 3,059 | 1.65 | 1.92 | 1.3 | 1.11 | 1.6 | 11,022 on 16 Dec 2025 | Mass-casualty battle (flag) |
| Exercise Tiger | 13 Dec | 3,517 | 1,359 | +159% | 1,628 | 1,959 | 0.11 | 0.11 | 0.14 | 0.29 | 0.14 | 3,318 on 20 Feb 2026 | Training disaster, 749 dead (flag) |
| Concorde | 13 Dec | 2,902 | 3,415 | -15% | 3,524 | 3,454 | 0.98 | 1.03 | 1.37 | 0.89 | 0.98 | 31,730 on 21 Jan 2026 |  |
| Battle of Midway | 09 Dec | 2,665 | 2,398 | +11% | 2,849 | 2,867 | 1.07 | 1.04 | 0.97 | 1.05 | 1.17 | 4,748 on 14 Dec 2025 | Battle, heavy losses (flag) |
| Dissolution of the Soviet Union | 13 Dec | 2,645 | 2,354 | +12% | 2,763 | 2,731 | 1.2 | 1.27 | 1.1 | 1.06 | 1.11 | 9,038 on 26 Dec 2025 |  |
| Lockheed SR-71 Blackbird | 12 Dec | 2,574 | 3,618 | -29% | 3,611 | 3,929 | 0.73 | 0.72 | 0.78 | 0.77 | 0.87 | 3,997 on 28 Feb 2026 |  |
| Soviet–Afghan War | 12 Dec | 2,478 | 2,206 | +12% | 2,777 | 2,706 | 1.17 | 1.17 | 1.27 | 1.15 | 1.28 | 4,552 on 27 Feb 2026 | War, heavy casualties (flag) |
| Boeing B-52 Stratofortress | 09 Dec | 2,358 | 2,262 | +4% | 4,534 | 5,193 | 0.67 | 0.66 | 0.76 | 0.64 | 1.29 | 7,322 on 24 Jan 2026 |  |
| Hindenburg disaster | 09 Dec | 2,335 | 2,918 | -20% | 2,679 | 2,654 | 0.95 | 0.89 | 0.98 | 1.03 | 0.99 | 4,322 on 8 Feb 2026 | Disaster (excluded) |
| Berlin Wall | 09 Dec | 2,026 | 2,302 | -12% | 2,413 | 2,447 | 0.93 | 0.88 | 1.02 | 0.97 | 0.96 | 4,074 on 25 Jan 2026 |  |
| Tsar Bomba | 09 Dec | 2,009 | 2,320 | -13% | 2,568 | 2,639 | 0.99 | 0.98 | 1.01 | 0.91 | 1.09 | 4,461 on 1 Dec 2025 | Nuclear-explosion imagery (caution) |
| Manhattan Project | 09 Dec | 1,833 | 1,835 | +0% | 2,511 | 2,468 | 1.33 | 1.37 | 1.22 | 1.08 | 1.44 | 4,384 on 21 Dec 2025 | Ends in Hiroshima/Nagasaki (flag) |
| Operation Mincemeat | 09 Dec | 1,789 | 1,896 | -6% | 2,122 | 1,855 | 0.96 | 1.08 | 2.5 | 1.13 | 1.34 | 34,989 on 2 Jan 2026 | Centres on a corpse (caution) |
| Antonov An-225 Mriya | 09 Dec | 1,703 | 1,995 | -15% | 2,194 | 2,209 | 1.12 | 1.08 | 0.98 | 1.04 | 0.99 | 3,809 on 24 Feb 2026 | Destroyed in current war (flag) |
| Cuban Missile Crisis | 09 Dec | 1,695 | 2,007 | -16% | 2,764 | 2,660 | 1.08 | 1.02 | 1.59 | 1.27 | 1.3 | 7,332 on 5 Jan 2026 |  |
| Lockheed U-2 | 12 Dec | 1,690 | 1,711 | -1% | 2,068 | 2,087 | 0.86 | 0.85 | 1.17 | 1.11 | 1.08 | 5,269 on 18 Feb 2026 |  |
| Robert Hanssen | 09 Dec | 1,669 | 2,100 | -21% | 2,230 | 1,943 | 1.01 | 1.21 | 1.98 | 1.68 | 1.12 | 33,928 on 7 Jan 2026 | Espionage |
| Kim Philby | 09 Dec | 1,536 | 1,760 | -13% | 1,711 | 1,683 | 0.85 | 0.87 | 1.04 | 1.4 | 0.95 | 3,899 on 19 Feb 2026 |  |
| Christmas truce | 13 Dec | 1,336 | 667 | +101% | 852 | 506 | 8.39 | 12.06 | 1.57 | 1.09 | 5.07 | 24,257 on 25 Dec 2025 | WWI: outside Cold War/WWII scope |
| Tupolev Tu-95 | 09 Dec | 1,326 | 1,214 | +9% | 1,503 | 1,593 | 0.94 | 1.02 | 0.76 | 0.72 | 1.09 | 4,508 on 25 Dec 2025 | In current war use (flag) |
| Tupolev Tu-160 | 09 Dec | 1,302 | 1,072 | +21% | 1,137 | 1,128 | 1.12 | 1.17 | 1.1 | 0.92 | 1.21 | 2,750 on 18 Dec 2025 | In current war use (flag) |
| Aircraft carrier | 09 Dec | 1,281 | 1,343 | -5% | 2,105 | 2,003 | 1.05 | 1.11 | 1.46 | 1.55 | 1.47 | 5,342 on 28 Feb 2026 |  |
| Mil Mi-24 | 09 Dec | 1,270 | 1,327 | -4% | 1,566 | 1,555 | 1.06 | 1.06 | 1.14 | 1.15 | 1.12 | 2,619 on 27 Feb 2026 | In current war use (flag) |
| Operation Paperclip | 09 Dec | 1,128 | 1,187 | -5% | 2,015 | 1,948 | 1.31 | 1.2 | 1.46 | 1.33 | 1.41 | 4,495 on 2 Jan 2026 |  |
| Enigma machine | 09 Dec | 1,103 | 1,227 | -10% | 1,286 | 1,327 | 1.01 | 0.98 | 0.95 | 0.92 | 1.0 | 2,451 on 18 Dec 2025 |  |
| Hungarian Revolution of 1956 | 09 Dec | 1,088 | 2,222 | -51% | 1,426 | 1,412 | 1.07 | 1.04 | 1.01 | 0.87 | 1.19 | 2,314 on 25 Jan 2026 | Violent repression (flag) |
| Mikoyan-Gurevich MiG-25 | 12 Dec | 1,076 | 1,172 | -8% | 1,279 | 1,229 | 1.88 | 1.57 | 1.31 | 0.93 | 1.62 | 8,006 on 5 Dec 2025 |  |
| Aldrich Ames | 09 Dec | 1,035 | 1,394 | -26% | 2,000 | 1,318 | 0.97 | 1.01 | 6.76 | 1.42 | 1.22 | 125,847 on 7 Jan 2026 | Betrayed agents later executed (caution) |
| Convair B-36 Peacemaker | 09 Dec | 990 | 1,176 | -16% | 1,237 | 1,254 | 0.92 | 0.84 | 1.07 | 0.97 | 0.94 | 3,492 on 16 Jan 2026 |  |
| Cambridge Five | 09 Dec | 946 | 1,058 | -11% | 1,128 | 1,123 | 0.95 | 1.01 | 1.08 | 1.18 | 1.1 | 2,428 on 27 Dec 2025 |  |
| Sputnik 1 | 09 Dec | 885 | 930 | -5% | 1,119 | 1,193 | 0.8 | 0.74 | 0.85 | 0.86 | 0.94 | 1,423 on 29 Jan 2026 |  |
| Typhoon-class submarine | 12 Dec | 881 | 896 | -2% | 964 | 916 | 1.17 | 1.26 | 1.3 | 1.14 | 1.26 | 3,180 on 28 Jan 2026 |  |
| Tupolev Tu-144 | 12 Dec | 826 | 941 | -12% | 906 | 872 | 1.24 | 1.42 | 1.21 | 0.96 | 1.12 | 3,469 on 21 Jan 2026 |  |
| Francis Gary Powers | 12 Dec | 799 | 733 | +9% | 925 | 895 | 0.96 | 1.11 | 1.48 | 1.06 | 1.27 | 3,414 on 21 Jan 2026 |  |
| Lockheed A-12 | 12 Dec | 799 | 1,027 | -22% | 1,065 | 1,103 | 0.9 | 0.94 | 0.96 | 0.9 | 0.94 | 1,862 on 20 Jan 2026 |  |
| North American XB-70 Valkyrie | 09 Dec | 716 | 964 | -26% | 909 | 907 | 1.35 | 1.06 | 1.09 | 0.89 | 1.07 | 4,748 on 2 Dec 2025 |  |
| Stanislav Petrov | 09 Dec | 693 | 708 | -2% | 878 | 887 | 0.74 | 0.69 | 1.48 | 0.91 | 0.85 | 14,083 on 7 Jan 2026 |  |
| Kirov-class battlecruiser | 09 Dec | 683 | 744 | -8% | 862 | 812 | 1.71 | 2.45 | 1.13 | 0.91 | 1.45 | 9,081 on 23 Dec 2025 |  |
| Space Race | 09 Dec | 639 | 610 | +5% | 822 | 864 | 0.82 | 0.7 | 0.96 | 0.96 | 0.88 | 1,324 on 12 Dec 2025 |  |
| Battle of the Atlantic | 09 Dec | 559 | 542 | +3% | 747 | 720 | 1.48 | 1.38 | 1.3 | 1.1 | 1.47 | 2,130 on 10 Dec 2025 | Mass-casualty campaign (flag) |
| Rudolf Abel | 09 Dec | 541 | 527 | +3% | 649 | 538 | 1.78 | 2.53 | 2.25 | 1.31 | 2.24 | 3,178 on 27 Dec 2025 |  |
| Akula-class submarine | 09 Dec | 534 | 448 | +19% | 571 | 539 | 1.35 | 1.36 | 1.52 | 1.07 | 1.38 | 2,441 on 18 Jan 2026 |  |
| Bletchley Park | 09 Dec | 520 | 573 | -9% | 611 | 629 | 0.92 | 0.96 | 0.93 | 0.95 | 0.96 | 940 on 18 Dec 2025 |  |
| Prague Spring | 09 Dec | 501 | 565 | -11% | 648 | 626 | 1.29 | 1.2 | 1.31 | 1.13 | 1.33 | 1,215 on 5 Jan 2026 |  |
| Lun-class ekranoplan | 12 Dec | 501 | 496 | +1% | 590 | 551 | 0.87 | 0.83 | 1.37 | 1.69 | 0.91 | 9,341 on 24 Feb 2026 |  |
| Oleg Gordievsky | 09 Dec | 473 | 617 | -23% | 608 | 573 | 1.05 | 1.01 | 1.89 | 0.93 | 1.3 | 8,770 on 7 Jan 2026 |  |
| USS Nautilus (SSN-571) | 09 Dec | 464 | 528 | -12% | 541 | 535 | 1.08 | 1.11 | 1.23 | 1.0 | 1.14 | 2,099 on 21 Jan 2026 |  |
| Berlin Blockade | 12 Dec | 461 | 446 | +3% | 640 | 658 | 0.98 | 0.85 | 1.03 | 1.17 | 1.03 | 2,901 on 24 Feb 2026 |  |
| Apollo 8 | 12 Dec | 436 | 412 | +6% | 1,157 | 1,370 | 0.61 | 0.73 | 0.63 | 0.6 | 1.49 | 1,670 on 24 Dec 2025 |  |
| NORAD Tracks Santa | 13 Dec | 433 | 123 | +251% | 356 | 53 | 65.86 | 109.29 | 2.83 | 1.43 | 19.87 | 43,727 on 24 Dec 2025 |  |
| Project Azorian | 09 Dec | 429 | 606 | -29% | 388 | 348 | 1.17 | 1.15 | 1.0 | 1.13 | 1.14 | 2,000 on 19 Feb 2026 | K-129 crew deaths (caution) |
| 1960 U-2 incident | 09 Dec | 418 | 456 | -8% | 563 | 552 | 1.01 | 1.01 | 1.42 | 1.09 | 1.08 | 2,135 on 20 Jan 2026 |  |
| Checkpoint Charlie | 09 Dec | 388 | 466 | -17% | 488 | 507 | 1.0 | 0.97 | 0.9 | 0.9 | 0.99 | 598 on 8 Feb 2026 |  |
| Buran (spacecraft) | 12 Dec | 388 | 784 | -51% | 614 | 600 | 0.9 | 0.81 | 0.85 | 1.1 | 0.94 | 1,302 on 8 Dec 2025 |  |
| 1983 Soviet nuclear false alarm incident | 09 Dec | 361 | 435 | -17% | 459 | 463 | 0.91 | 0.85 | 1.24 | 0.95 | 1.03 | 1,503 on 3 Jan 2026 |  |
| Able Archer 83 | 09 Dec | 357 | 814 | -56% | 463 | 415 | 0.93 | 0.82 | 1.77 | 0.95 | 0.99 | 8,313 on 28 Jan 2026 |  |
| Kiev-class aircraft carrier | 12 Dec | 328 | 344 | -5% | 384 | 385 | 1.01 | 1.08 | 1.06 | 1.05 | 1.17 | 608 on 23 Dec 2025 |  |
| Caspian Sea Monster | 12 Dec | 311 | 333 | -7% | 386 | 365 | 0.82 | 0.82 | 0.92 | 2.07 | 0.89 | 10,614 on 24 Feb 2026 |  |
| Viktor Belenko | 12 Dec | 305 | 250 | +22% | 368 | 404 | 0.87 | 0.84 | 0.75 | 0.7 | 1.27 | 1,126 on 24 Feb 2026 |  |
| Apollo–Soyuz | 09 Dec | 289 | 274 | +5% | 424 | 490 | 0.54 | 0.51 | 0.6 | 0.63 | 0.78 | 456 on 28 Jan 2026 |  |
| Glomar Explorer | 09 Dec | 279 | 251 | +11% | 268 | 270 | 0.97 | 0.98 | 1.0 | 0.97 | 1.06 | 725 on 17 Jan 2026 |  |
| Alfa-class submarine | 12 Dec | 255 | 247 | +3% | 367 | 304 | 0.82 | 0.83 | 3.4 | 1.4 | 0.83 | 6,421 on 18 Jan 2026 |  |
| Oleg Penkovsky | 09 Dec | 244 | 272 | -10% | 316 | 287 | 1.24 | 1.45 | 1.82 | 1.25 | 1.73 | 965 on 7 Jan 2026 |  |
| Operation Linebacker II | 12 Dec | 237 | 230 | +3% | 309 | 302 | 1.69 | 2.12 | 0.98 | 0.92 | 1.59 | 1,289 on 18 Dec 2025 | Bombing campaign (flag) |
| Operation Fortitude | 09 Dec | 204 | 236 | -14% | 263 | 272 | 0.8 | 0.76 | 0.95 | 0.99 | 0.96 | 678 on 3 Feb 2026 |  |
| Operation Christmas Drop | 13 Dec | 196 | 47 | +318% | 42 | 16 | 16.05 | 20.29 | 1.74 | 0.86 | 9.47 | 1,475 on 24 Dec 2025 |  |
| Gail Halvorsen | 12 Dec | 156 | 663 | -77% | 174 | 99 | 1.3 | 1.27 | 0.94 | 0.98 | 1.11 | 237 on 25 Dec 2025 |  |
| Ghost Army | 09 Dec | 153 | 188 | -19% | 169 | 166 | 0.95 | 0.82 | 0.96 | 1.01 | 0.91 | 336 on 10 Dec 2025 |  |
| Soviet submarine K-219 | 09 Dec | 138 | 123 | +12% | 139 | 132 | 1.32 | 1.37 | 1.35 | 0.95 | 1.4 | 307 on 11 Dec 2025 | Submarine disaster (excluded) |
| Defection of Viktor Belenko | 12 Dec | 106 | 84 | +27% | 113 | 113 | 1.45 | 1.35 | 1.08 | 0.96 | 1.43 | 368 on 24 Feb 2026 |  |
| Berlin Airlift | 09 Dec | 75 | 103 | -27% | 79 | 76 | 0.98 | 0.97 | 1.0 | 0.95 | 1.0 | 104 on 24 Feb 2026 |  |
| Operation Gold | 09 Dec | 70 | 67 | +5% | 63 | 58 | 1.33 | 1.51 | 1.46 | 1.06 | 1.33 | 399 on 24 Dec 2025 |  |
| Corona (satellite) | 12 Dec | 53 | 45 | +17% | 59 | 60 | 0.88 | 0.85 | 0.99 | 1.14 | 0.98 | 179 on 22 Feb 2026 |  |
| Ekranoplan | 12 Dec | 41 | 41 | +1% | 50 | 51 | 0.9 | 0.86 | 0.98 | 1.24 | 0.92 | 481 on 24 Feb 2026 |  |

Not in the table (too small or unreliable): Bridge of Spies (8 a day; the title is mostly a redirect), K-19 (redirect, 1 a day), Alexeyev KM (0–1 a day; the article lives under "Caspian Sea Monster").

Year-on-year context: in the same 14-day window, most articles were 10–45% below 2025 (Cold War −35%, Cuban Missile Crisis −46%, Manhattan Project −44%, SR-71 −14%, Typhoon −12%; the "yoy" field in metrics.json). The Wikimedia Foundation reported human pageviews down about 8% year on year (Mar–Aug 2025 vs 2024) and linked it to AI search summaries and social video ([TechCrunch](https://techcrunch.com/2025/10/18/wikipedia-says-traffic-is-falling-due-to-ai-search-summaries-and-social-video)). Axios (Oct 2026) quotes an 8% fall "in the latest year" ([Axios](https://www.axios.com/2026/10/02/wikipedia-ceo-ai-traffic-loss)).

Notable one-day spikes inside the windows, so averages aren't misread:
- Aldrich Ames: 125,847 on 7 Jan 2026; Robert Hanssen 33,928, Stanislav Petrov 14,083 and Oleg Gordievsky 8,770 the same day. Why: Ames died in federal prison on 5 Jan 2026 ([PBS NewsHour](https://www.pbs.org/newshour/world/cia-turncoat-aldrich-ames-who-sold-u-s-secrets-to-the-soviets-dies-in-prison-at-84); [Washington Times/AP](https://m.washingtontimes.com/news/2026/jan/6/aldrich-ames-dies-sold-us-secrets-soviets/)). The January ratios for these spy articles are driven by that **news event, not by the season**.
- Operation Mincemeat: 34,989 on 2 Jan 2026 (cause not found: no TV or streaming event turned up in search). Concorde: 31,730 on 21 Jan 2026 (the 50th anniversary of the first commercial Concorde flights, 21 Jan 1976; date known, coverage not looked up). Kirov-class: 9,081 on 23 Dec 2025 (cause not found). Lun-class ekranoplan 9,341 and Caspian Sea Monster 10,614 on 24 Feb 2026 (same day, cause not found).
- Pearl Harbor's 12-month peak was 129,270 on 20 Mar 2026; Normandy landings' was 96,834 on 6 Jun 2026 (D-Day anniversary); B-52's was 109,478 on 16 Jun 2026 (news, from the video 4 research).

### Inferences
- Clean candidates with the most current readers: **Alan Turing / Enigma / Bletchley Park** (Turing 5,515 a day, but Enigma only 1,103 and Bletchley 520); **Concorde** (2,902; civil, Cold War-era Anglo-French project); **Dissolution of the Soviet Union** (2,645); **SR-71** (2,574, falling −29%); **B-52** (2,358); **Berlin Wall** (2,026); **U-2** (1,690); **Robert Hanssen** (1,669); **Kim Philby** (1,536).
- The channel's machine lane (Typhoon 881, Tu-144 826, A-12 799, Kirov 683, Akula 534, Nautilus 464, Alfa 255) is a steady 250–900 a day. Video 4 showed that the angle matters more than this raw level (reports of 10 and 13 Dec).

### Gaps
- **Not measured (HTTP 429; stopped per the rate-limit rule):** Iowa-class battleship, German battleship Bismarck, German battleship Tirpitz, Yamato-class battleship, Nuremberg trials, Siege of Bastogne, Earthrise, Venona project, Klaus Fuchs, Julius and Ethel Rosenberg, Hungnam evacuation, Battle of Chosin Reservoir, Eddie Slovik (per-article), Oscar-class submarine, Ohio-class submarine, Lockheed F-117 Nighthawk, Northrop B-2 Spirit, Boeing B-29 Superfortress, Boeing B-17 Flying Fortress, Avro Lancaster, Supermarine Spitfire, Messerschmitt Me 262, PT boat, Doolittle Raid, Battle of Okinawa (per-article), USS Arizona (per-article), Battle of Stalingrad, Operation Market Garden, Bay of Pigs Invasion, V-2 rocket, Tiger I, M4 Sherman, Wernher von Braun, USS Enterprise (CV-6), Duga radar, Sukhoi T-4, Operation Ivy Bells, Arcadia Conference, James Stagg.
- **Not refreshed (data from 9 Dec, 4 days old):** all rows marked "09 Dec", including Battle of Midway, Cuban Missile Crisis, Kirov-class, Project Azorian, B-52, Cold War. Battle of the Bulge ends 12 Dec (today's refresh was rate-limited).
- For the series ending 9 Dec, the year-on-year window has only 9 of 14 days of 2025 data (those downloads start 1 Dec 2025).
- Wikipedia figures cover all English-language readers (US, UK, India, etc.); no country split is available per article.

## Q3. Which articles are rising sharply right now (last 14 days vs the 46 before), and why?

### Takeaway
Four kinds of rise show up. **Seasonal Christmas** articles (NORAD Tracks Santa +251%, Operation Christmas Drop +318%, Christmas truce +101%). **New streaming films**: *The Mosquito Bowl* (Mosquito Bowl +72%) and the D-Day drama *Pressure* on Netflix (Exercise Tiger +159%, Normandy landings +53%). **Anniversaries**: Pearl Harbor +162% (85th, 7 Dec) and Battle of the Bulge +35% (16 Dec). **Current-war aircraft** (Tu-160 +21%, flagged). Among clean Cold War topics, the rises are modest: Dissolution of the Soviet Union +12%, Francis Gary Powers +9%, Akula +19%, Viktor Belenko +22%.

### Cited Findings
(All from the per-article API, as in Q2; the last 7 days are listed oldest to newest.)
- **NORAD Tracks Santa**: 433 a day in the last 14 days vs 123 before (+251%). Last 7 days: 394, 334, 374, 466, 431, 443, 440. Normal level 53 a day. Why: seasonal tracking ahead of 24 Dec. Background from the video 5 research: [Smithsonian NASM](https://airandspace.si.edu/stories/editorial/why-norad-tracks-santa).
- **Operation Christmas Drop** (US Air Force humanitarian airdrop in Micronesia since 1952): 196 vs 47 (+318%); normal 16 a day; one-day 481 on 7 Dec.
- **Christmas truce** (1914): 1,336 vs 667 (+101%); last 7 days 1,324–1,691. **Outside the channel's Cold War/WWII scope.**
- **Attack on Pearl Harbor**: 11,245 vs 4,295 (+162%), but the rise is the anniversary spike (49,684 on 7 Dec, 29,132 on 8 Dec), back to 4,083 by 13 Dec. **Flag: mass-casualty attack.**
- **Mosquito Bowl** (the 1944 game article): 7,976 vs 4,624 (+72%); normal 638 a day (Mar–Oct). Its 12-month peak was 30,667 on 29 Nov 2026; still 3,068–5,835 a day in the last 7. Why: Netflix release 25 Nov ([Netflix Tudum](https://www.netflix.com/tudum/articles/the-mosquito-bowl)).
- **Exercise Tiger**: 3,517 vs 1,359 (+159%). The daily series jumps from 894 on 29 Nov to 2,507 on 30 Nov and 5,862 on 1 Dec. Likely cause: *Pressure* (which opens with Exercise Tiger) reportedly reached Netflix on 30 Nov ([FandomWire](https://fandomwire.com/brendan-fraser-saving-private-ryan-rival-pressure-netflix/); [Deseret News on the film's Exercise Tiger opening](https://www.deseret.com/entertainment/2026/05/25/pressure-demonstrates-the-high-stakes-and-need-for-good-weather-on-d-day/)). The matching dates are an inference. **Flag: training disaster with 749 dead.**
- **Normandy landings**: 5,463 vs 3,565 (+53%); last 7 days 3,632–7,054. Same probable cause (*Pressure*). **Flag: mass-casualty battle**, though the film's angle (the weather forecast and Eisenhower's decision, per Deseret News) is not combat.
- **Battle of the Bulge**: 3,565 vs 2,648 (+35%). Rising into the 16 Dec anniversary; last year it peaked at 11,022 on 16 Dec 2025. **Flag: mass-casualty battle.**
- **Dissolution of the Soviet Union**: 2,645 vs 2,354 (+12%); 4,894 on 8 Dec (the anniversary of the 8 Dec 1991 Belovezha Accords). Last year it peaked at 9,038 on 26 Dec 2025; the **35th anniversary is 25–26 Dec 2026**.
- **Akula-class submarine** +19% (534 vs 448); **Viktor Belenko** +22% (305 vs 250); **Defection of Viktor Belenko** +27% (106 vs 84); **Francis Gary Powers** +9% (799 vs 733); **Battle of Midway** +11% (2,665 vs 2,398); **Glomar Explorer** +11%. Small rises, no clear trigger found.
- **Tupolev Tu-160** +21% (1,302 vs 1,072; 12-month peak 3,472 on 2 Dec 2026) and **Tu-95** +9%. **Flag: in use in the current war.**
- **Falling**: Able Archer 83 −56%, Hungarian Revolution of 1956 −51% (after its 70th anniversary peak of 16,518 on 23 Oct 2026), Buran −51% (after 14,335 on 15 Nov 2026, the anniversary of its 1988 flight), Gail Halvorsen −77% (after a 22,371 spike on 18 Nov 2026, cause not found), SR-71 −29%, Project Azorian −29% (after 6,839 on 9 Nov 2026), Aldrich Ames −26%, XB-70 −26%, A-12 −22%, Robert Hanssen −21%.

### Inferences
- The clean risers with real volume are film-driven. The Mosquito Bowl and *Pressure* (D-Day weather and Eisenhower) are live now. A video whose angle is the *real story behind the Netflix film* would ride that search interest. Both border on flagged categories (deaths at Okinawa; D-Day).
- The Cold War-specific December rise to plan around is the **35th anniversary of the Soviet collapse (25–26 Dec)**. It's already +12%, and last year it rose to 9,038 on 26 Dec.

### Gaps
- No search confirmed why Gail Halvorsen (18 Nov), Viktor Belenko (+22%) or Akula (+19%) rose.
- The *Pressure* Netflix date (30 Nov) rests on one source, and Peacock's exclusive window conflicts with it. Checking Netflix's own title page would settle it.

## Q4. Which articles have a predictable December–February seasonal rise?

### Takeaway
Last winter, the large, predictable December rises were all Christmas-linked: **NORAD Tracks Santa** (×20 median, ×109 over 15–31 Dec; 43,727 on 24 Dec 2025), **Operation Christmas Drop** (×9.5 median), **Christmas truce** (×5, WWI) and **Rudolf Abel** (×2.2, probably TV showings of *Bridge of Spies*; cause not verified). Next come the December anniversaries: **Battle of the Bulge** (×1.6, flagged), **Operation Linebacker II** (×1.6, flagged), **Apollo 8** (×1.5 on the median, but below its 2026 base, which a 22,702 spike on 6 Apr 2026 inflated), **Kirov-class** (×1.45) and **Dissolution of the Soviet Union** (peak on 26 Dec). Most Cold War machines show a mild winter lift of ×1.1–1.4 (Typhoon 1.26, Akula 1.38, Tu-144 1.12, MiG-25 1.62). Several US aircraft are *lower* in winter (SR-71 0.87, B-52 0.67 by monthly mean). January–February rises for spy articles were news-driven (Ames's death), not seasonal.

### Cited Findings
"Median ratio" = median daily views 15 Dec 2025–10 Jan 2026 ÷ median daily views 1 Mar–31 Oct 2026. "Ahead" = the average of the 28 days after the same date last year ÷ the 14 days before it. It answers: last year, from this point in December, how much did the next four weeks rise? All from the per-article API.

| Article | Normal (Mar–Oct 2026) | 15–31 Dec 2025 avg | Median ratio | Dec / Jan / Feb 2025–26 avg | "Ahead" (next 4 wks vs last 2, last year) | Peak last winter | Flag |
|---|---|---|---|---|---|---|---|
| NORAD Tracks Santa | 53 | 5,792 | 19.87 | 3,511 / 151 / 76 | 5.35 | 43,727 on 24 Dec 2025 | Clean; "made for kids" risk (video 5 report) |
| Operation Christmas Drop | 16 | 325 | 9.47 | 256 / 28 / 14 | 1.28 | 1,475 on 24 Dec 2025 | Clean; small |
| Christmas truce | 506 | 6,102 | 5.07 | 4,242 / 793 / 551 | 2.17 | 24,257 on 25 Dec 2025 | WWI, out of scope |
| Rudolf Abel | 538 | 1,361 | 2.24 | 959 / 1,213 / 703 | 2.50 | 3,178 on 27 Dec 2025 | Espionage, clean |
| Oleg Penkovsky | 287 | 416 | 1.73 | 355 / 523 / 359 | 1.39 | 965 on 7 Jan 2026 (Ames news day) | Espionage; executed 1963 (caution) |
| MiG-25 | 1,229 | (1.57 × base) | 1.62 | 1.88 / 1.31 / 0.93 × base | 0.68 | 8,006 on 5 Dec 2025 | Clean |
| Battle of the Bulge | 3,059 | 5,873 | 1.60 | 5,048 / 3,978 / 3,406 | 1.31 | 11,022 on 16 Dec 2025 | Mass-casualty (flag) |
| Operation Linebacker II | 302 | 640 | 1.59 | 510 / 297 / 278 | 1.51 | 1,289 on 18 Dec 2025 | Bombing campaign (flag) |
| Apollo 8 | 1,370 | 1,000 | 1.49 | 835 / 865 / 827 | 1.37 | 1,670 on 24 Dec 2025 | Clean; base inflated by 22,702 on 6 Apr 2026 |
| Battle of the Atlantic | 720 | 994 | 1.47 | 1,069 / 936 / 792 | 0.97 | 2,130 on 10 Dec 2025 | Flag |
| Aircraft carrier | 2,003 | (1.11 × base) | 1.47 | 1.05 / 1.46 / 1.55 × base | 1.08 | 5,342 on 28 Feb 2026 | Clean |
| Kirov-class battlecruiser | 812 | 1,989 | 1.45 | 1,387 / 918 / 735 | 2.28 | 9,081 on 23 Dec 2025 (one day) | Clean |
| Manhattan Project | 2,468 | 3,381 | 1.44 | 3,278 / 3,021 / 2,667 | 1.00 | 4,384 on 21 Dec 2025 | Flag (Hiroshima) |
| Operation Paperclip | 1,948 | (1.20 × base) | 1.41 | 1.31 / 1.46 / 1.33 × base | 0.94 | 4,495 on 2 Jan 2026 | Clean |
| Soviet submarine K-219 | 132 | 181 | 1.40 | 175 / 179 / 126 | 1.29 | 307 on 11 Dec 2025 | Disaster (excluded) |
| Akula-class submarine | 539 | 733 | 1.38 | 725 / 822 / 578 | 0.85 | 2,441 on 18 Jan 2026 | Clean |
| Operation Mincemeat | 1,855 | 2,003 | 1.34 | 1,772 / 4,634 / 2,097 | 2.68 | 34,989 on 2 Jan 2026 (one day) | Caution (corpse) |
| Operation Gold (Berlin Tunnel) | 58 | 88 | 1.33 | 77 / 85 / 61 | 1.32 | 399 on 24 Dec 2025 | Clean; tiny |
| Cuban Missile Crisis | 2,660 | (1.02 × base) | 1.30 | 1.08 / 1.59 / 1.27 × base | 1.07 | 7,332 on 5 Jan 2026 | Clean |
| Oleg Gordievsky | 573 | (1.01 × base) | 1.30 | 1.05 / 1.89 / 0.93 × base | 0.99 | 8,770 on 7 Jan 2026 (Ames news) | Clean |
| B-52 | 5,193 | (0.66 × base) | 1.29 | 0.67 / 0.76 / 0.64 × base | 1.16 | 7,322 on 24 Jan 2026 | Base inflated by a 109,478 news day in Jun 2026 |
| Francis Gary Powers | 895 | 993 | 1.27 | 861 / 1,323 / 949 | 1.41 | 3,414 on 21 Jan 2026 | Clean |
| Typhoon-class submarine | 916 | 1,154 | 1.26 | 1,076 / 1,196 / 1,046 | 1.09 | 3,180 on 28 Jan 2026 | Clean (video 4) |
| Cold War | 4,791 | (1.02 × base) | 1.22 | 1.10 / 1.32 / 1.16 × base | 0.88 | 7,501 on 7 Jan 2026 | Clean |
| Dissolution of the Soviet Union | 2,731 | 3,468 | 1.11 | 3,287 / 3,000 / 2,884 | 1.05 | 9,038 on 26 Dec 2025 | Clean; 35th anniversary 25–26 Dec 2026 |
| Tupolev Tu-144 | 872 | 1,238 | 1.12 | 1,080 / 1,056 / 840 | 1.30 | 3,469 on 21 Jan 2026 | Clean |
| Robert Hanssen | 1,943 | 2,351 | 1.12 | 1,971 / 3,851 / 3,265 | 1.48 | 33,928 on 7 Jan 2026 (Ames news) | Espionage |
| Concorde | 3,454 | (1.03 × base) | 0.98 | 0.98 / 1.37 / 0.89 × base | 1.05 | 31,730 on 21 Jan 2026 (50th anniversary of service) | Civil; not military |
| SR-71 | 3,929 | (0.72 × base) | 0.87 | 0.73 / 0.78 / 0.77 × base | 0.93 | 3,997 on 28 Feb 2026 | Clean; lower in winter |

(Rows given as "× base" use the ratios from metrics.json; the absolute averages weren't separately extracted for those articles.)

Background on the Christmas-linked topics (from the video 5 research): NORAD's Santa tracking began at CONAD in 1955 ([Smithsonian NASM](https://airandspace.si.edu/stories/editorial/why-norad-tracks-santa); [National Guard](https://www.nationalguard.mil/News/Article-View/Article/1718698/santa-tracking-all-began-as-a-newspaper-ad-error/)). Eddie Slovik's execution was approved on 23 Dec 1944 ([HISTORY.com](https://www.history.com/this-day-in-history/december-23/the-execution-of-eddie-slovik-is-authorized)). The Mosquito Bowl was played on Christmas Eve 1944 ([History.co.uk](https://www.history.co.uk/articles/the-mosquito-bowl-marines-american-football)).

### Inferences
- **Seasonal winners for a Cold War/WWII channel, ranked by the size and reliability of the December rise among clean topics:**
  1. NORAD Tracks Santa (×20–100, peak 24 Dec; already chosen as video 5).
  2. Dissolution of the Soviet Union (2,600–3,500 a day; one-day 9,038 on 26 Dec; 35th anniversary this year).
  3. Rudolf Abel / the Abel–Powers exchange (×2.2 holiday median, ×2.5 "ahead"). A story that runs through Abel, Francis Gary Powers (×1.27, Jan 1.48 × base) and the U-2 incident (Jan 1.42 × base) has a repeat winter lift. The trigger (possibly *Bridge of Spies* TV airings) is not verified.
  4. Kirov-class battlecruiser (late-December lift, ×2.45 over 15–31 Dec, though one day of 9,081 drives most of it; median ×1.45).
  5. Apollo 8 (peak 24 Dec, small).
- **Mild winter lift (×1.2–1.4) for Soviet naval topics** (Typhoon 1.26, Akula 1.38, Kirov 1.45). That supports keeping the naval-and-CIA lane through January.
- **Don't count on a winter lift for US aircraft** (SR-71, A-12, U-2, B-52 are flat or lower in December).
- January spikes for spy articles (Ames, Hanssen, Gordievsky, Petrov, Penkovsky on 7 Jan) came from news (Ames's death) and won't repeat.

### Gaps
- Seasonal data is missing for the unmeasured titles listed in Q2: Hungnam evacuation (Dec 1950 "Christmas miracle"), Battle of Chosin Reservoir (Nov–Dec 1950), Siege of Bastogne, Earthrise (24 Dec 1968), Arcadia Conference (Dec 1941), Venona, the Rosenbergs and Klaus Fuchs.
- Only one winter (2025–26) is measured, so "predictable" means it happened last year, not proven across several years. A second winter (2024–25) wasn't downloaded because of the rate limits.
- The Rudolf Abel spike (3,178 on 27 Dec 2025) and the Kirov spike (9,081 on 23 Dec 2025) have no confirmed cause.
