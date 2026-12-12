# Flow image prompts for video 4, with the line each image starts on (cue).
# Usage: python3 prompts.py  -> writes ../../image_prompt_parts/*.txt
import os, re
S = "Painted documentary illustration in a 1980s defence-report gouache and acrylic style, cold Arctic palette of ice blue, steel grey, deep navy and faded red, visible brushstrokes, soft cinematic light, wide 16:9 composition, no text, no letters, no numbers, no logos."
NF = " Faces in shadow, hidden or turned away, no recognisable real person."
TY = "a gigantic 1980s Soviet ballistic missile submarine with an enormously wide, blunt, rounded black hull, a broad flat deck in front of the sail with two rows of missile hatch covers, a tall streamlined sail set well back toward the stern, no numbers, no markings"
US = "a 1980s US Navy Sturgeon-class nuclear attack submarine with a long black cylindrical hull and a tall narrow sail with diving planes on it, no hull numbers, no markings"
YK = "a 1970s Soviet ballistic missile submarine with a long black hull, a sail set far forward with diving planes on it and a long raised flat missile deck behind the sail, no numbers"
cap = lambda s: s[0].upper() + s[1:]
P4 = {
1: ("THREE SUBMARINES AT THE POLE", [
("The top of the world.", "The frozen Arctic Ocean at the North Pole under a pale low sun, endless white sea ice with jagged pressure ridges to the horizon, no people, no ships."),
("Then the ice cracks open", "The tall black sail of "+US+" breaking up through thick sea ice, its diving planes turned vertical, slabs of ice tipping and sliding off, snow spray in the air, grey Arctic light."),
("The United States Navy had come here to practise", "Three black submarine sails standing up through the sea ice a short distance apart under a low sun, small figures of sailors in heavy cold-weather parkas walking on the ice between them."+NF),
("Because somewhere beneath this same frozen ocean", "View from beneath the Arctic ice: the rough underside of the ice like a ceiling glowing faint blue where light comes through, and far below in the dark water the huge shadowy shape of a submarine gliding past."),
("The largest submarine ever built.", cap(TY)+", on the surface in grey Arctic waters, seen from a low angle near the waterline so it looks enormous, waves breaking along its wide hull, low clouds."),
("For years, American spy satellites watched it", "A large 1980s reconnaissance satellite with long solar panels in orbit high above the Arctic, the curve of the Earth below with clouds and white sea ice, black space above."),
("The CIA studied it, counted it", "A 1980s intelligence office at night: analysts in shirts and ties bent over light tables covered with large black-and-white overhead photographs, magnifiers and rulers, desk lamps, a wall of filing cabinets."+NF),
]),
2: ("THE PROBLEM", [
("In the 1960s, the Soviet Union began building submarines", cap(YK)+", leaving a snowy northern naval base at dusk, tugboats beside it, dark water, snow-covered hills."),
("the submarines had to cross the ocean", cap(YK)+", on the surface in a heavy Atlantic swell at night, spray over its deck, a stormy sky with a little moonlight."),
("a secret network called SOSUS", "The dark ocean floor far below the surface, a long armoured cable running across the sand to a row of large cylindrical listening devices, faint blue light from far above, small fish."),
("Early Soviet submarines were noisy.", "A 1970s US Navy listening station: sailors at long rows of consoles watching paper chart recorders print dark streaky lines, green screen glow, headphones, a dim windowless room."+NF),
("could find them and follow them", "Deep underwater in dark blue water, two submarines in a line, a sleek American attack submarine following a larger Soviet missile submarine at a distance, a faint trail of bubbles."),
("the Barents Sea in the north", "A Soviet naval base in a snowy fjord on the Arctic coast, several black missile submarines moored at long piers, low hills, a pale winter sun on the horizon."),
("Under the ice, no aircraft could drop sonar buoys", "A 1980s four-engine propeller maritime patrol aircraft flying low over endless broken sea ice, grey sky, no markings."),
("cracking and grinding", "Close view of Arctic pack ice: huge white slabs pushed against each other and tilted up into a jagged ridge, dark water in the cracks, blowing snow."),
]),
3: ("BUILDING THE GIANT", [
("The job went to Severodvinsk", "A vast Soviet shipyard on a frozen northern bay at dusk in winter, an enormous construction hall with tall gates, cranes, snow on the roofs, lights coming on."),
("laid the keel of something new", "Inside an enormous submarine construction hall, giant curved black steel hull sections on supports, welders' sparks, tiny workers on scaffolding showing the huge scale, haze in the air."+NF),
("The reason was inside.", "A cutaway painting of a giant submarine seen from the front at an angle, showing two long cylindrical inner hulls side by side inside one very wide outer hull, a smaller compartment between and above them, technical illustration style."),
("large and solid-fuelled", "On a snowy pier in winter, a large crane lowering a long, thick, dark grey missile canister into an open hatch on the wide deck of a giant submarine, sailors guiding it."+NF),
("And it was built for the ice.", "The tall sail of "+TY+", rising up through thick Arctic ice, slabs of ice sliding off its wide black deck, snow in the air, cold blue light."),
("a sauna, and even a small swimming pool", "Inside a submarine: a small tiled swimming pool in a narrow compartment with wooden wall panels, a curved ceiling with pipes and lamps, calm water, no people."),
("In 1980, the first Typhoon was launched.", cap(TY)+", floating out of the gates of a huge construction hall onto dark water, tugboats beside it, a winter evening, shipyard lights reflected in the water."),
]),
4: ("WHAT THE CIA SAW", [
("From space, a submarine shipyard is hard to hide.", "A painted view looking straight down from very high above at a snowy shipyard by a frozen bay, long construction halls, piers and the dark shape of a very wide submarine hull beside a pier, soft painted detail."),
("CIA analysts studied the pictures", "Close view of an analyst's hands at a glowing light table measuring a large black-and-white overhead photograph with a ruler and a magnifier, a desk lamp, coffee cup, 1980s office."),
("It was how the Soviets meant to use it.", "A Washington office at night in the 1980s: a large painted map of the Arctic on the wall, a desk with stacked folders and a reading lamp, an empty leather chair, rain on the window."),
("operate under the Arctic icecap", cap(TY)+", seen from below and to the side, moving slowly under a ceiling of thick ice lit faint blue through cracks, dark water."),
("American submarines would have to go in after them", cap(US)+", moving through dark water under the ice, huge ice keels hanging down from the ice above, a faint beam of light."),
("learn to operate, and fight, under the ice", "Inside the control room of a 1980s American submarine, sailors in blue uniforms at consoles watching a sonar screen that shows the ice above as a jagged line, dim red and blue light, periscope in the middle."+NF),
("The ice would not be a safe hiding place.", "Three black submarine sails standing up through the sea ice at the North Pole under a low golden sun, seen from far away, long shadows on the snow, small figures on the ice."+NF),
]),
5: ("WHAT HAPPENED", [
("They joined the Northern Fleet during the 1980s", "Two gigantic 1980s Soviet ballistic missile submarines, each with an enormously wide, blunt, rounded black hull, a broad flat deck in front of the sail with two rows of missile hatch covers and a tall streamlined sail set well back toward the stern, no numbers, no markings, moored side by side at a pier in a snowy Arctic fjord, dark hills, a low winter sun, small figures of sailors on the pier."+NF),
("Russia inherited the giant submarines", cap(TY)+", tied up at a neglected pier in the 1990s, rust streaks and peeling black coating on its hull, snow, grey sky, no people."),
("tied up at the pier", "A few sailors in long dark greatcoats walking along an icy, empty pier past the huge idle black hull of a giant submarine, grey winter light, puddles and snow."+NF),
("one of the giants arrived at Severodvinsk", cap(TY)+", being towed by small tugboats into a shipyard harbour on a calm summer evening, low sun, cranes in the distance."),
("helping to pay for their dismantling", "Inside a large dry dock, the enormous wide hull of a giant submarine partly cut open, sections removed, cranes overhead, sparks from cutting torches, tiny workers showing the scale."+NF),
("It was rebuilt as a test ship", cap(TY)+", at sea in calm grey water under a high overcast sky, a thin wake behind it, an escort ship far away on the horizon."),
("the last Typhoon in service was finally retired", cap(TY)+", moored alone at a quiet pier at dusk, light snow falling, its lights off, the water still."),
]),
6: ("ENDING", [
("On the machine itself, the CIA was close.", "An archive table under a desk lamp: a stack of large black-and-white overhead photographs, a ruler, a magnifier and a closed folder, dust in the light, dark room."),
("Not one Typhoon ever fired a missile in war.", "The long wide deck of a giant black submarine with two rows of closed round missile hatches, covered in a thin layer of snow, quiet grey light, no people."),
("The ice is still there.", "The Arctic sea ice at dawn, endless white pressure ridges under a pale pink and blue sky, total stillness, no people, no ships."),
("And submarines still move beneath it", "View from beneath the Arctic ice: a ceiling of ice glowing pale blue-green, and far away in the dark water the faint silhouette of a submarine passing."),
]),
}
if __name__ == '__main__':
    VID = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out = os.path.join(VID, 'image_prompt_parts'); os.makedirs(out, exist_ok=True)
    parts = sorted(os.listdir(os.path.join(VID, 'voiceover_parts')))
    allp = []
    for s, (title, items) in P4.items():
        txt = open(os.path.join(VID, 'voiceover_parts', parts[s-1])).read()
        flat = ' '.join(txt.split()); last = -1
        lines = [f'VIDEO 4 - PART 0{s}: {title}  ({len(items)} images)',
                 f'Make each image in 16:9. Save it with the name shown, for example 0{s}_001.png.',
                 'Copy only the prompt text under each name.', '']
        for i, (cue, pr) in enumerate(items, 1):
            k = flat.find(cue); assert k > last, (s, cue); last = k
            name = f'0{s}_{i:03d}'; full = pr + ' ' + S
            lines += [f'{name}   (line: "{cue}...")', full, '']
            allp.append(f'{name}\n{full}\n\n')
        name = parts[s-1][:-4] + ' - image prompts.txt'
        open(os.path.join(out, name), 'w').write('\n'.join(lines))
    open(os.path.join(out, 'Prompts only - video 4.txt'), 'w').write('\n'.join(allp))
    print(sum(len(v[1]) for v in P4.values()), 'prompts')
