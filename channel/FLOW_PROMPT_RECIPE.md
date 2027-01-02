# Flow image prompts: the recipe we use

Every Flow prompt is built from the same parts, in this order:

**[What is in the picture]** + **[people line, only if people are in it]** + **[style line]**

Make each image in 16:9 and save it with its number (01_001.png, 01_002.png ...).

---

## 1. What is in the picture

One or two sentences: the place, the time (year or decade), the main object, the light and weather.

- Describe machines by their shape, not their name. Flow doesn't know what a "Typhoon" or "SR-71" looks like, so spell it out:
  - Typhoon: *"a gigantic 1980s Soviet ballistic missile submarine with an enormously wide, blunt, rounded black hull, a broad flat deck in front of the sail with two rows of missile hatch covers, a tall streamlined sail set well back toward the stern, no numbers, no markings"*
  - SR-71: *"a long, flat, matte-black Cold War spy plane with a sharply pointed nose, sharp ridged edges running along both sides of its body, two large engines set into thin delta wings, each engine with a pointed cone at the front, and two black tail fins leaning inwards, no markings"*
- Always add **"no numbers, no markings"** to ships, planes and vehicles.

## 2. People line (add whenever people appear)

```
Faces in shadow, hidden or turned away, no recognisable real person.
```

## 3. Style line (paste at the end of every prompt)

**Video 4 style (cold Arctic, 1980s):**
```
Painted documentary illustration in a 1980s defence-report gouache and acrylic style, cold Arctic palette of ice blue, steel grey, deep navy and faded red, visible brushstrokes, soft cinematic light, wide 16:9 composition, no text, no letters, no numbers, no logos.
```

**Videos 1–3 style (warmer, 1940s–60s):**
```
Painted documentary illustration in a mid-century gouache style, muted Cold War palette of steel blue, slate grey, faded red and warm sepia, visible brushstrokes, soft cinematic light, wide 16:9 composition, no text, no letters, no numbers, no logos.
```

Use one style for a whole video so every picture matches.

---

## Full example (video 4, image 01_007)

```
A 1980s intelligence office at night: analysts in shirts and ties bent over light tables covered with large black-and-white overhead photographs, magnifiers and rulers, desk lamps, a wall of filing cabinets. Faces in shadow, hidden or turned away, no recognisable real person. Painted documentary illustration in a 1980s defence-report gouache and acrylic style, cold Arctic palette of ice blue, steel grey, deep navy and faded red, visible brushstrokes, soft cinematic light, wide 16:9 composition, no text, no letters, no numbers, no logos.
```

## Never in a prompt

- Real, recognisable people (Kennedy, Khrushchev and so on). They only appear in real archive photos.
- Nuclear explosions, destruction, disasters, anything graphic.
- Text, numbers, flags with writing, logos.

## Where the past prompt files are

- Video 4: `videos/04-typhoon-under-the-ice/image_prompt_parts/` (one file per part, plus "Prompts only - video 4.txt")
- Video 3: `videos/03-cuba-invasion-what-if/image_prompt_parts/`
- Video 2: `videos/02-sr71-blackbird/image_prompt_parts/`
- Video 1: `videos/01-cold-war-start-to-finish/image_prompts.txt`
