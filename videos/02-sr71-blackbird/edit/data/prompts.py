# Image prompts for video 2, with the line each image starts on (cue).
# Run: python3 edit/data/prompts.py  -> writes image_prompts.txt and image_prompts.md
import os, re
STYLE = ("Painted documentary illustration in a mid-century gouache style, muted Cold War palette of steel blue, "
         "slate grey, faded red and warm sepia, visible brushstrokes, soft cinematic light, wide 16:9 composition, "
         "no text, no letters, no numbers, no logos.")
JET = ("a long, flat, matte-black Cold War spy plane with a sharply pointed nose, sharp ridged edges running along "
       "both sides of its body, two large engines set into thin delta wings, each engine with a pointed cone at the "
       "front, and two black tail fins leaning inwards, no markings")
U2 = "a slender grey high-altitude spy plane with very long, thin straight wings, like a jet-powered glider, no markings"
SUIT = "a bulky golden-brown full pressure suit and a round sealed helmet, like an astronaut's"

P = {
1: [
("Sixteen miles above the ground", f"High above the Earth, {JET}, flying level, the curved horizon below, the sky above it deep blue fading to almost black, a thin glow of atmosphere on the horizon."),
("Far below, you can see the curve", "The view down from extreme altitude: the curve of the Earth, scattered white clouds and brown land far below, a deep dark-blue sky at the top of the frame."),
("In the back seat of a long black jet", f"Inside a cramped 1970s jet cockpit, the back seat, rows of round dials and switches, one small red warning lamp glowing, the gloved hand of a crew member in {SUIT} reaching toward it."),
("Somewhere down there, a missile", "Rugged mountains far below at dusk seen from very high, a thin white smoke trail rising from a valley into the sky."),
("The crew does not dive.", f"A pilot in {SUIT}, seen from behind and to the side, gloved hand pushing the throttle levers forward, glowing instruments ahead."),
("That was the standard answer.", f"{JET}, racing ahead with glowing engine exhausts, a thin missile smoke trail far behind and below it, curving down and falling short."),
("The aircraft was the Lockheed SR-71", f"Side view of {JET} parked on a long runway at sunset, a few ground crew standing small beside it, showing its great length."),
("Only thirty-two were ever built.", "A row of identical long, flat, matte-black spy planes with pointed noses and inward-leaning tail fins, parked in a line on an airfield at dawn, no markings."),
("It flew so fast that its skin", "Extreme close-up of dark titanium aircraft skin in flight, rivets and panel seams, heat haze shimmering over the surface, a hint of orange glow on the leading edge."),
("It leaked fuel while it sat on the runway.", "Close-up under the belly of a matte-black jet on a concrete runway, drops of fuel falling from the seams and forming shiny puddles that reflect the morning sky."),
("Its crews dressed like astronauts.", f"Two aircrew in {SUIT} walking side by side across a hangar floor toward a black jet, seen from behind."),
("This is the story of how the Blackbird", f"{JET}, taking off at dusk with two long orange afterburner flames, the runway lights streaking past."),
],
2: [
("In the 1950s, the United States badly wanted", "A 1950s intelligence office, men in shirts and ties leaning over large black-and-white aerial photographs on a light table, magnifying glasses in hand, faces in shadow."),
("Its answer was a spy plane called the U-2", f"{U2}, flying very high above a sea of white clouds in morning light."),
("Soviet fighters were getting better", "A row of silver swept-wing 1950s jet fighters parked on a snowy airfield in a pine forest, no markings, grey winter sky."),
("and so were surface-to-air missiles", "A long slender missile on a launch rail in a forest clearing, a radar dish beside it, 1960, soldiers in greatcoats seen small in the distance, no markings."),
("On the first of May, 1960", f"{U2}, very high over a wide spring landscape of forests and plains, a thin smoke trail rising toward it from far below."),
("Powers survived, and was captured.", "A white parachute lying crumpled in a spring field near a small village of wooden houses, villagers walking toward it in the distance."),
("Flying high was no longer enough.", "A pilot's helmet resting on a desk under a lamp in a dark office, an open map beside it, quiet and somber."),
("The next answer would be speed.", f"{JET}, seen as a dark silhouette streaking across a bright pale sky, motion blur behind it."),
("Lockheed had a secretive design team", "A plain windowless hangar in the California desert in the late 1950s, a few parked cars, a guard at the closed door, heat haze."),
("led by a gifted engineer", "An engineer in a white shirt and tie seen from behind at a drafting table covered with large aircraft drawings, a slide rule and pencils, late 1950s office."),
("His team set out to build an aircraft fast enough", "Engineers gathered around drafting tables with drawings of a long, flat, pointed aircraft seen from above, cigarette smoke and desk lamps, late 1950s."),
("The first customer was the CIA", "Two hands, one signing a document and one holding it steady, on a dark wooden desk in a 1950s government office, a fountain pen, blank paper, no readable writing."),
("The A-12 first flew in April 1962", f"{JET}, with a single cockpit, taking off from a remote dry lake-bed airstrip in the Nevada desert at dawn, bare mountains behind."),
("It needed years of work before it was ready", "Mechanics in overalls working on a huge jet engine in a bright hangar, tools and ladders around it, early 1960s."),
("and the CIA flew its first real mission", f"{JET}, very high above green jungle-covered mountains and winding rivers in Southeast Asia, clouds below."),
("While the A-12 was still being tested", f"{JET}, with two separate cockpits one behind the other, parked in a hangar, a crew ladder against its side."),
("It first flew on the twenty-second of December, 1964", f"{JET}, lifting off from a desert runway on a clear winter morning, a small group of engineers watching from beside the runway."),
("In 1968, after only about a year", f"{JET}, being slowly towed into a dark hangar by a small tractor, the big doors half closed."),
],
3: [
("To understand the Blackbird", f"Close-up of the pointed nose of {JET} in flight at high altitude, heat haze shimmering around it, the edges glowing faintly orange."),
("At more than three times the speed of sound", f"{JET}, in flight, with painted lines of shock waves fanning back from its pointed nose and wings, like a diagram in a 1960s engineering book."),
("On the Blackbird, outside surfaces reached", f"{JET}, flying high in thin blue air, the front edges of its wings and nose glowing dull red-orange with heat."),
("That is hot enough to badly weaken", "A sheet of ordinary aluminium, warped and buckled, lying on a scorched steel workbench in a laboratory, 1960s."),
("So Kelly Johnson's team built it almost entirely of titanium", "Workers in a 1960s aircraft factory carrying large curved panels of dull grey metal, sparks from a machine in the background."),
("There is an irony in where some of that metal came from.", "A cold northern seaport in winter, a cargo ship being loaded with stacks of grey metal ingots by cranes, snow on the dock, no flags."),
("Ben Rich, who later ran the Skunk Works", "An old hardback book lying open on a desk with blank pages, next to a small model of a long black jet, under a warm lamp."),
("through third parties and dummy companies", "A dim office with stacked wooden shipping crates, two men in overcoats exchanging a sealed envelope, faces in shadow, 1960s."),
("The heat did something else.", f"Side view of {JET}, parked on a hot runway, visible gaps along its panel seams, heat haze from the concrete."),
("So its panels were made to fit loosely", "Close-up of dark metal aircraft panels on the ground with small visible gaps between them, rivets and seams, harsh daylight."),
("On the ground, before takeoff", f"{JET}, on a runway at dawn, fuel dripping from its underside into puddles, a mechanic crouching to look underneath."),
("A typical mission needed several refuellings", f"A large four-engine tanker jet with a long refuelling boom connected to {JET}, flying just behind and below it above the clouds."),
("Each time, the crew had to slow down", f"{JET}, descending through a layer of white cumulus clouds toward a large tanker aircraft flying ahead."),
("The panels over its fuel tanks shrank", f"{JET}, connected to a tanker's refuelling boom, a thin white trail of fuel vapour streaming back from its body."),
("Then the crew disconnected, lit the afterburners", f"{JET}, pulling away from a tanker with two bright orange afterburner flames, climbing steeply into a darkening blue sky."),
("Even its shape was unusual.", f"Top-down view of {JET}, flying over a white cloud layer, its flat shape and pointed nose clearly visible."),
("Sharp edges ran along both sides of the body", f"Rear three-quarter view of {JET}, its two tail fins leaning inwards and the sharp ridged edge along its side catching the light."),
("All of this was meant to make it harder to see on radar.", "A large radar antenna turning at night under a starry sky, a green glowing radar screen in the window of a small hut beside it."),
("For an aircraft more than a hundred feet long", f"{JET}, inside a big hangar, a line of mechanics standing along its side, showing how long it is."),
],
4: [
("Two Pratt and Whitney J58 engines", "A huge jet engine with an afterburner section on a stand in a brightly lit workshop, mechanics in overalls beside it, 1960s."),
("They had a very hard job.", f"{JET}, roaring down a runway at takeoff, two long afterburner flames with bright diamond patterns in the exhaust."),
("At those speeds, the air arrives far too fast", "Front view of a large round jet engine intake on a black aircraft, a big pointed cone sitting in the centre of the opening."),
("As the aircraft accelerated, the spike moved", "A cutaway painting of a jet engine intake with a pointed cone in the middle and flowing lines of air being slowed down inside, like a 1960s engineering illustration, no labels."),
("When it worked, it was brilliant.", f"{JET}, cruising smoothly high above the clouds in golden morning light."),
("If a shock wave slipped out of place", f"View over the shoulder of a pilot in {SUIT}, gripping the control stick, the horizon outside tilted sharply."),
("and the aircraft would swing violently", f"{JET}, yawing sideways in the sky, one engine's flame gone out, the other still burning."),
("Here is something that surprises most people.", "The two round engine exhausts of a black jet in flight at night, glowing orange, long blue-orange flames behind them."),
("Two people flew it.", f"Two cockpits one behind the other on {JET}, seen from above and to the side, a helmeted crew member in each."),
("Behind the pilot sat the reconnaissance systems officer", f"Inside the rear cockpit of a 1970s spy plane, small screens and many dials, a crew member in {SUIT} with the visor down."),
("Both wore full pressure suits", f"A suit-up room with lockers, two technicians helping a crew member into {SUIT}, a reclining chair beside them."),
("And the RSO had a lot to run.", "Technicians lifting a large aerial camera into an open equipment bay under the nose of a black jet in a hangar."),
("A radar that looked out to the side", "A coastline with a harbour seen from extremely high above, a faint translucent fan of radar beams sweeping across it from the side."),
("And jamming systems", "A dark ground radar station at night, an operator's round radar screen filled with fuzzy static and noise, seen from behind."),
("But the Blackbird's real protection", f"{JET}, high above the curve of the Earth with the sun on the horizon, the sky above almost black."),
("And when a missile was launched", f"A missile smoke trail arcing up from the ground and falling away far below and behind {JET}, which is speeding on untouched."),
],
5: [
("In March 1968, the first SR-71s arrived at Kadena", "A row of long, flat, matte-black spy planes parked on a tropical airfield beside the sea, palm trees and green hills, warm light, no markings."),
("From there, they flew reconnaissance missions", f"{JET}, very high above a jungle river valley in Southeast Asia, mist in the valleys."),
("Over Vietnam, the Blackbird met exactly the threat", "Seen from very high above, a small jungle clearing with missile launchers and a radar dish, tiny and far below, misty green hills."),
("Surface-to-air missiles were fired at it.", f"Several white missile smoke trails rising from a hazy jungle landscape and curving down far short of {JET}, flying high above."),
("It was the same story for the rest of its career", f"{JET}, landing on a runway with a large drag parachute open behind it, evening light."),
("For the next two decades", "A globe on a wooden desk under a lamp, a small model of a long black jet resting beside it, maps rolled up in the background."),
("In April 1986, after American aircraft", f"{JET}, high over a Mediterranean coastline at dawn, a sandy shore, blue sea and a distant city."),
("SR-71s flew over the country to photograph the results.", "Large black-and-white aerial photographs spread on a light table, an analyst's hands holding a magnifying glass over them, no readable writing."),
("Its records came almost by the way.", f"{JET}, in a steep climb into a deep dark-blue sky, the Earth's haze far below."),
("And yet it was never cheap to keep flying.", f"Ground crew working around {JET} in a hangar at night, tool carts, hoses and work lights."),
("By the late 1980s, people in Washington", "The United States Capitol building at dusk in the late 1980s, bare trees, a few cars passing, lights coming on."),
],
6: [
("By the late 1980s, satellites in orbit", "A large reconnaissance satellite with solar panels in orbit above the Earth, the dark night side below, city lights faint."),
("and air defences on the ground were improving", "A row of late-1980s missile launchers and a large radar dish on a plain at sunset, no markings."),
("In January 1990, the Air Force stopped flying it.", "A long black jet under a protective cover in an empty hangar, a single work light above it, dust in the air."),
("But one Blackbird had one more trip to make.", f"{JET}, being rolled out of a hangar into the early morning light of the California desert, crew walking beside it."),
("On the sixth of March, 1990", f"{JET}, taking off at early morning with afterburners lit, a few palm trees and low hills in the background."),
("In the front seat was Lieutenant Colonel Ed Yeilding", f"Two aircrew in {SUIT} climbing a ladder into the two cockpits of a black jet, seen from behind, no faces visible."),
("They flew from Los Angeles to Washington", f"{JET}, very high above the patchwork of American farmland and the snow-capped Rocky Mountains, clear winter air."),
("They landed at Dulles International Airport", f"{JET}, landing at a large airport with a terminal that has a sweeping curved roof, a crowd watching behind a fence."),
("and handed the aircraft over to the Smithsonian", f"{JET}, displayed inside a huge arched museum hangar, visitors walking around it looking up."),
("That was not quite the end. In 1995", f"Mechanics pulling a large tarpaulin off {JET} in a hangar, dust in the light."),
("NASA kept flying Blackbirds", f"{JET}, flying low over the Mojave desert with a small white chase plane following it, dry lake beds below."),
("Today, the Blackbird's work is done by satellites and by drones", "A long-winged unmanned drone flying above the clouds, a satellite glinting in the dark sky above it, no markings."),
("But think about what the Blackbird was.", f"Low angle view looking up at {JET} displayed in a dark museum hall, dramatic light along its edges."),
("Thirty-two were built.", f"{JET}, flying into the sunset over the ocean, alone, orange sky."),
("It went faster.", f"{JET}, accelerating away into a dark blue sky with two bright afterburner flames, a missile trail falling far behind it."),
],
}
TITLES = {1: 'Cold open', 2: 'Why speed, 1955 to 1968', 3: 'Built for heat', 4: 'How it flew', 5: 'On mission', 6: 'The last flight'}

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); vid = os.path.dirname(os.path.dirname(here))
    vo = open(os.path.join(vid, 'voiceover.md')).read()
    boxes = re.findall(r'```\n(.*?)```', vo, re.S)
    lines, md = [], ['# Video 2: image prompts for Google Flow', '',
                     'Make each image in 16:9 and save it with the name shown (for example `01_001.png`). '
                     'The cue is the line of the script where the picture appears.', '']
    n = 0
    for s in range(1, 7):
        flat = ' '.join(boxes[s - 1].split())
        md += [f'## Part {s:02d}: {TITLES[s]}', '']
        for k, (cue, p) in enumerate(P[s], 1):
            assert cue in flat, (s, cue)
            full = p[0].upper() + p[1:] + ' ' + STYLE
            lines.append(full); n += 1
            md += [f'**{s:02d}_{k:03d}**  ·  cue: "{cue}"', '', '```', full, '```', '']
    open(os.path.join(vid, 'image_prompts.txt'), 'w').write('\n'.join(lines) + '\n')
    open(os.path.join(vid, 'image_prompts.md'), 'w').write('\n'.join(md))
    print(n, 'prompts')
