"""tools/wiki.py: write MediaWiki articles (wikitext in .md files) about the 2003 build of
Diddy Kong Pilot, one per subject. Facts come from the ROM and this
repository's research; the prose is original."""
import os, re, struct, sys, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = ROOT + '/wiki'
sys.path.insert(0, ROOT + '/tools')
import characters  # noqa: E402

rom = open(ROOT + '/baserom.gba', 'rb').read()
GAME = 'Diddy Kong Pilot (2003)'
G = "''[[%s|Diddy Kong Pilot]]''" % GAME
CAT = '[[Category:%s]]' % GAME
os.makedirs(OUT, exist_ok=True)
pages = {}


def page(title, text, cats=()):
    if text.startswith('#REDIRECT'):
        pages[title] = text
        return
    body = text.strip() + '\n\n' + CAT + ''.join('\n[[Category:%s]]' % c for c in cats) + '\n'
    pages[title] = body


def fname(title):
    return re.sub(r'[^A-Za-z0-9._()\-]+', '_', title).strip('_') + '.md'


def stars(n):
    return '★' * n + '☆' * (5 - n)


def tech_note():
    return ("''This section is for readers interested in how the game works internally. Addresses are "
            "for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''\n\n")


# ------------------------------------------------------------------ data --
L = open(ROOT + '/assets/text/frontend.txt').read().split('\n')
strings, tabs, cur = {}, [], None
for l in L:
    m = re.match(r'^(\d{3}): (.*)$', l)
    if m:
        strings[int(m.group(1))] = m.group(2)
        continue
    if l.startswith('['):
        cur = []
        tabs.append(cur)
        continue
    if cur is not None and re.match(r'^[\d ]+$', l.strip() or 'x'):
        cur += [int(x) for x in l.split()]
T = tabs[0]


def txt(e):
    return strings.get(T[e], '?')


courses = []
for c in range(48):
    n, lv, rv = struct.unpack_from('<3I', rom, 0x51D40 + 0x2C * c)
    courses.append((txt(n), lv, rv))
cups = []
for k in range(8):
    w = struct.unpack_from('<6I', rom, 0x51654 + 24 * k)
    cups.append((txt(w[0]), list(w[1:5]), w[5]))


def objcount(lv):
    p = ROOT + '/assets/levels/%02d/objects.s' % lv
    if not os.path.exists(p):
        return {}
    return collections.Counter(re.findall(r'@ class \d+ (\w+)', open(p).read()))


def checkpoints(lv):
    p = ROOT + '/assets/levels/%02d/checkpoints.s' % lv
    return open(p).read().count('\tcheckpoint ') if os.path.exists(p) else 0


def path_nodes(lv):
    flags, n = struct.unpack_from('<Hh', rom, struct.unpack_from('<I', rom, 0x7146C0 + lv * 0x94 + 0x38)[0] - 0x08000000)
    return n


recs = characters.records(rom)
PRETTY = ['Klap Trap', 'Dixie Kong', 'Diddy Kong', 'Kritter', 'Funky Kong', 'Donkey Kong', 'Klump', 'K. Rool', 'Cranky Kong']
STARS = {'Diddy Kong': (3, 3, 2), 'Dixie Kong': (3, 4, 1), 'Funky Kong': (4, 2, 3), 'Donkey Kong': (4, 3, 4),
         'Kritter': (3, 4, 2), 'Klap Trap': (2, 5, 1), 'Klump': (4, 2, 4), 'K. Rool': (5, 1, 5), 'Cranky Kong': (5, 4, 2)}
TEAM = {'Diddy Kong': 'Team Kong', 'Dixie Kong': 'Team Kong', 'Funky Kong': 'Team Kong', 'Donkey Kong': 'Team Kong',
        'Kritter': 'Team Krem', 'Klap Trap': 'Team Krem', 'Klump': 'Team Krem', 'K. Rool': 'Team Krem', 'Cranky Kong': 'Team Cranky'}


def rec(k):
    return dict(zip(characters.FIELDS, struct.unpack_from('<29i', rom, recs[k])))


# ------------------------------------------------------------ characters --
CHAR_TEXT = {
    'Diddy Kong': "The game's title character and the default pick on the select screen. Diddy is the all-rounder of [[Team Kong]]: average speed and acceleration, a light frame, and turning that is neither sharp nor sluggish. He is the natural choice for learning the courses.",
    'Dixie Kong': "Dixie is the lightest of [[Team Kong]] and accelerates better than Diddy, which makes her quick to recover after being hit or slowed. She also turns more sharply than any other Kong, at the cost of being easily pushed around in a crowd.",
    'Funky Kong': "Funky trades acceleration for top speed: he takes longer to get going, but once he is up to speed he is one of the faster Kongs. His medium weight keeps him steady in traffic.",
    'Donkey Kong': "The heavyweight of [[Team Kong]]. Donkey Kong has a high top speed and solid acceleration, and his weight lets him hold his line when other racers bump into him, though he turns no faster than Diddy.",
    'Kritter': "Kritter is the [[Team Krem]] counterpart of Diddy: middle-of-the-road speed, a good acceleration rating and a light build, and it turns exactly like Diddy.",
    'Klap Trap': "The smallest Kremling and the lightest racer in the game. Klap Trap has the best acceleration on the select screen and turns very sharply, but its top speed is the lowest of the cast, so it relies on clean lines through corners.",
    'Klump': "Klump is a heavy, fast Kremling with slow acceleration. Like Donkey Kong, its weight makes it hard to knock aside, and it turns more slowly than the lighter racers.",
    'K. Rool': "The leader of the Kremlings and the heaviest racer. The select screen rates K. Rool highest for speed and weight and lowest for acceleration. In flight he turns the slowest of anyone and climbs slowly, but no one dives faster.",
    'Cranky Kong': "Cranky is the only member of [[Team Cranky]], the expert team. He is the opponent in [[Cranky Challenge]], and he comments on the player's progress between races. As a racer he is by far the fastest plane in the game and turns the sharpest, while staying light.",
}
# idle animations on the character select screen: the count at +0x14 of the front-end character records
IDLE = []
for k in range(9):
    n = struct.unpack_from('<I', rom, 0x511B4 + 0x38 * k + 0x14)[0]
    IDLE.append('a single idle animation repeats, with a pause of about a second between plays' if n == 1 else
                'one of %s idle animations plays at a time, picked at random, with a pause of about a second in between' % ['', '', 'two', 'three', 'four'][n])
for k, name in enumerate(PRETTY):
    r = rec(k)
    s = STARS[name]
    team = TEAM[name]
    a, b = struct.unpack_from('<2I', rom, recs[k] + 0x74)
    acc = struct.unpack_from('<33i', rom, a - 0x08000000)
    drag = struct.unpack_from('<33i', rom, b - 0x08000000)
    rank_speed = sorted([rec(i)['top_speed'] for i in range(9)], reverse=True).index(r['top_speed']) + 1
    text = """'''%s''' is one of the nine playable characters in %s and a member of [[%s]].

== In the game ==
%s

On the character select screen, %s is rated:
{| class="wikitable"
! Speed !! Acceleration !! Weight
|-
| %s || %s || %s
|}

== Technical details ==
%sEach character's handling comes from a 0x84-byte record. %s's is record %d (character number %d), at ROM address <code>0x%08X</code>.

{| class="wikitable"
! Value !! %s !! Notes
|-
| Top speed || %d || %s of the nine racers
|-
| Turn speed || %d || how fast the heading changes while steering
|-
| Turn response || %d || how quickly turning and banking build up
|-
| Top climbing speed || %d || vertical speed limit going up
|-
| Top diving speed || %d || vertical speed limit going down
|-
| Weight value || %d || the record field that most likely drives the Weight rating
|}

Two 33-entry curves set how quickly the plane speeds up and slows down at each speed, from standing still (entry 0) to top speed (entry 32): with the accelerate button held, %s gains %d per frame from a standstill and up to %d at best; released, the plane slows by %d to %d per frame.

On the character select screen %s is animated: %s.

The select screen's ratings are a guide rather than a readout: they do not follow the record values exactly. For example, the game rates K. Rool's speed higher than Cranky's, but Cranky's actual top speed is far higher.

== See also ==
* [[%s]]
* [[Characters in Diddy Kong Pilot (2003)]]
""" % (name, G, team, CHAR_TEXT[name], name, stars(s[0]), stars(s[1]), stars(s[2]), tech_note(), name, k, r['id'],
       recs[k] + 0x08000000, name, r['top_speed'], ['fastest', '2nd', '3rd', '4th', '5th', '6th', '7th', '8th', '9th'][rank_speed - 1],
       r['turn_speed'], r['turn_response'], r['climb_max'], r['dive_max'], r['f24'], name, acc[0], max(acc), -drag[0], -min(drag),
       name, IDLE[k], team)
    page(name, text, ['%s characters' % GAME])

rows = '\n'.join('|-\n| [[%s]] || [[%s]] || %s || %s || %s || %d' % (n, TEAM[n], stars(STARS[n][0]), stars(STARS[n][1]),
                                                                     stars(STARS[n][2]), rec(PRETTY.index(n))['top_speed'])
                 for n in ['Diddy Kong', 'Dixie Kong', 'Funky Kong', 'Donkey Kong', 'Kritter', 'Klap Trap', 'Klump', 'K. Rool', 'Cranky Kong'])
page('Characters in Diddy Kong Pilot (2003)', """%s has nine playable characters, split into three teams. The team chosen at the start decides who can be picked and which cups are raced.

{| class="wikitable"
! Character !! Team !! Speed !! Acceleration !! Weight !! Actual top speed
%s
|}

The star ratings are the ones shown on the character select screen. The last column is the top speed stored in each character's record (see the individual articles); it shows that the ratings are only approximate.
""" % (G, rows))

# ------------------------------------------------------------------ teams --
TEAMS = {
    'Team Kong': ("the beginner team", ['Diddy Kong', 'Dixie Kong', 'Funky Kong', 'Donkey Kong'],
                  "Team Kong races the [[Klap Trap Kup]], [[Kritter Kup]], [[Klump Kup]] and [[K.Rool Kup]], on the sixteen race courses run in their normal direction. Winning as Team Kong ends with the team picture of the four Kongs on the credits screen."),
    'Team Krem': ("the intermediate team (named Team Kremling in the game's menus)", ['Kritter', 'Klap Trap', 'Klump', 'K. Rool'],
                  "Team Krem races the [[Dixie Cup]], [[Diddy Cup]], [[Funky Cup]] and [[Donkey Cup]], made of the same sixteen courses flown in reverse, each under its own name. If the Kremlings beat all four bosses, Cranky complains that the game has turned into 'Kremling Pilot'."),
    'Team Cranky': ("the expert team", ['Cranky Kong'],
                    "Cranky is the team's only member and flies the Kong cups. A win by Team Cranky leads Cranky to boast about renaming the game 'Cranky Pilot'."),
}
for t, (desc, members, cupstxt) in TEAMS.items():
    page(t, """'''%s''' is %s in %s.

== In the game ==
Members: %s.

%s

== Technical details ==
%sThe chosen team is kept in the game's setup block (<code>gGameSetup+0x14</code>: 0 Team Kong, 1 Team Cranky, 2 Team Krem). The credits screen shows a different full-screen picture for each team.
""" % (t, desc, G, ', '.join('[[%s]]' % m for m in members), cupstxt, tech_note()), ['%s teams' % GAME])

# ------------------------------------------------------------------ items --
odds = struct.unpack_from('<72I', rom, 0x84F05C)
ITEMS = {1: 'Zinger', 2: 'three Zingers', 3: 'Pink Buzz', 4: 'three Pink Buzzes', 5: 'TNT Barrel', 6: 'Rambi',
         7: 'Wrench Barrel', 8: 'Blue Buzz'}


def odds_table(types):
    out = ['{| class="wikitable"', '! Item !! ' + ' !! '.join(['1st'] + ['%dth' % (i + 1) if i > 2 else ['', '2nd', '3rd'][i] for i in range(1, 8)])]
    for t in types:
        out.append('|-\n| %s || ' % ITEMS[t] + ' || '.join(str(odds[t * 8 + i]) for i in range(8)))
    out.append('|}')
    return '\n'.join(out)


ITEM_TEXT = {
    'Barrel': ("Item barrels float along every race course. Flying into one gives the racer a random item, shown in the corner of the screen until it is used. What comes out depends on the racer's current position: the leader mostly gets [[Zinger]]s and [[Pink Buzz]]es, racers from 2nd to 5th place can get a [[Blue Buzz]] to chase down the leader, and those at the back are likely to get [[Rambi]] or the [[Wrench Barrel]]. [[Battle]] mode never gives a Blue Buzz, and in a boss race the leader gets Zingers, Rambi or the Wrench Barrel while the racer behind gets Pink Buzzes, a TNT Barrel, Rambi or the Wrench Barrel.",
               "Barrels are level objects of the ''powerup'' class. The item is chosen by <code>weaponAllocate</code> from a table of weights for the racer's ''item level'', which is its current race position (0 for the leader, 7 for last place). Each column is a set of percentages that adds up to 100. There are separate tables for each mode: single-player and multiplayer cups, Cranky Challenge, two- to four-player versus, two- to four-player battle, and one for each pair of bosses (all four boss tables are the same). The cup and versus tables are identical:\n\n%s\n\nThe weapon types in the racer's item slot (racer object <code>+0x108</code>, bits 16 and up) are: 1 Zinger, 2 three Zingers, 3 Pink Buzz, 4 three Pink Buzzes, 5 TNT Barrel, 6 Rambi, 7 Wrench Barrel, 8 Blue Buzz. A triple item counts down through internal types 9 and 10. The item is used with the B button." % odds_table(range(1, 9))),
    'Bullet': ("Every plane has a gun that fires a stream of small bullets straight ahead. It needs no pick-up and is always available, so it is the basic way to harass the racers in front, pop [[Target Balloon]]s and fight in [[Battle]] mode.",
               "A shot is a ''pellet'' object (<code>init_pellet</code>, <code>act_pellet</code>): it takes the plane's position, flies for a short time with a small hitbox and vector hit test, and hurts the racer it touches."),
    'Coin': ("Silver coins appear only in [[Cranky Challenge]]. Cranky hides six on every track, and to beat a challenge the player has to collect all six and still finish ahead of him; winning the race without every coin does not count.",
             "Coins are ''silvercoin'' level objects; each race course places exactly six. The HUD keeps a count (<code>act_hud_silvercoin</code>), and a collected coin's shadow is removed so it disappears cleanly."),
    'KONG Letters': ("The letters K, O, N and G are spread around each race course. Collecting all four in a cup earns an extra retry, which Cranky points out to players who keep losing.",
                     "Letters are ''kong'' level objects; every race course places eight. <code>act_hud_kong</code> shows which have been found."),
    'Target Balloon': ("One or two balloons float above each race course, as targets for the planes' guns.",
                       "Balloons are ''balloon'' level objects (<code>init_balloon</code>, <code>act_balloon</code>); courses have one or two."),
    'Zipper': ("Zippers are rings on the course that give a short burst of speed when flown through. Blue zippers also make the plane perform an automatic stunt during the boost, and a few courses have special zippers that briefly take over the steering to carry the plane along a set path.",
               "Three object classes: ''booster'' (the normal zipper), ''booster_blue'' (a boost that triggers a stunt) and ''booster_autopilot'' (the plane follows the level's autopilot path for a moment). The boost runs in stages: through the ring, then a flame trail (the ''turbo'' object), then the end of the boost."),
    'Pink Buzz': ("A homing insect fired forward at the racer ahead, which it chases and latches on to. It comes as a single shot or as a set of three. A known bug can leave its buzzing sound playing for the rest of the race (see [[Diddy Kong Pilot (2003) glitches]]).",
                  "Weapon types 3 (one) and 4 (three) (<code>weapon_fire_red_zinger</code>, object class 0x16; the code calls it the ''red zinger''). It is aimed at the racer directly ahead. In the cups it is given mainly to the leading racers."),
    'Blue Buzz': ("A homing insect that flies past everyone in between and goes straight for the racer in first place, announced by a loud buzz. Only racers from 2nd to 5th place get it from barrels.",
                  "Weapon type 8 (<code>weapon_fire_blue_zinger</code>, object class 0x17, the ''blue zinger''). The race monitor tracks its progress (<code>racemonitorBlueZingerProgress</code>). Tested in mGBA: fired from 6th place, it overtook the racers in 4th, 3rd and 2nd place in turn and reached the leader about 160 frames (under three seconds) later. Cups weights: 35, 25, 15, 15 for 2nd to 5th place, 0 otherwise."),
    'Zinger': ("A Zinger dropped just behind the plane as a hazard for whoever is following. It comes alone or as a set of three, and the leader gets it most often, as a way to defend first place.",
               "Weapon types 1 (one) and 2 (three) (<code>weapon_fire_yellow_zinger</code>, object class 0x15, the ''yellow zinger''). Tested in mGBA: the Zinger appears about 10 units behind the plane. Cups weights for the leader: 30 (one) and 20 (three)."),
    'TNT Barrel': ("A TNT Barrel thrown forward from the plane. About half a second later it sends the user surging forward at more than double speed, like a big [[Zipper]], while the barrel itself threatens the racers ahead. It is one of the most common items in the middle of the pack. In the [[Jungle Jig]] battle arena, TNT launchers also fire barrels on their own.",
                   "Weapon type 5 (<code>weapon_drop_tnt_barrel</code>, object class 0x22). Tested in mGBA: the barrel is about 20 units ahead of the plane a quarter of a second after use; about 30 frames after use the user's speed jumps from about 820 to about 1790 and the racer gets the same flag a zipper sets (<code>0x01000000</code> in racer flags <code>+0xA0</code>). Over two seconds the plane covered 703 units, against 370 without the item. Cups weights: 10 to 30 at every position. Battle arenas can also place ''tnt_launcher'' objects."),
    'Rambi': ("The Rambi item makes the racer invincible for a few seconds and gives an instant burst of speed: hits from other racers' weapons have no effect. It is mostly given to racers at the back, who also keep it for longer.",
              "Weapon type 6. Tested in mGBA: the speed jumped from 811 to 956 on use. It calls <code>racer_start_invincible</code> (or <code>comp_start_invincible</code> for computer players), which sets the invincibility flag and a timer of 300 frames, extended by the racer's item level."),
    'Wrench Barrel': ("The Wrench Barrel calls down lightning on the racers ahead. It is the rarest catch-up item and mostly reaches the last few places.",
                      "Weapon type 7 (<code>weapon_cast_lightning</code>; ''lightning'' and ''electric'' objects). Tested in mGBA: on use, a lightning object (class 0x24) appears at a racer far ahead. Cups weights: 5, 10, 20 and 40 for 5th to 8th place. The code notes it as player-only."),
}
for it, (play, tech) in ITEM_TEXT.items():
    page(it, """'''%s''' is an item or object in %s.

== In the game ==
%s

== Technical details ==
%s%s

== See also ==
* [[Items in Diddy Kong Pilot (2003)]]
""" % (it, G, play, tech_note(), tech), ['%s items' % GAME])
page('Items in Diddy Kong Pilot (2003)', """%s has a small set of items and course objects.

== Course objects ==
* [[Barrel]]s give a random item.
* [[Zipper]]s give a speed boost.
* [[KONG Letters]] earn an extra retry.
* [[Coin]]s are collected in [[Cranky Challenge]].
* [[Target Balloon]]s can be shot.

== Items from barrels ==
* [[Zinger]] (dropped as a hazard)
* [[Pink Buzz]] (homes in on the racer ahead)
* [[Blue Buzz]] (homes in on the leader)
* [[TNT Barrel]]
* [[Rambi]] (invincibility)
* [[Wrench Barrel]] (lightning)

Every plane also has an unlimited [[Bullet|gun]].

== Technical details ==
%sWhat a barrel gives depends on the racer's item level (0 for the leader up to 7) and on the game mode; see [[Barrel]] for the cups table.
""" % (G, tech_note()))

# --------------------------------------------------------------- courses --
THEME = {'Steamy Swoop': 'a jungle loop around a grassy clearing', 'Plain Pursuit': 'a wide triangular circuit across open plains',
         'Chilly Length': 'an icy course of long straights joined by hairpins over freezing water',
         'Magma Spurt': 'a stone track around a temple, with stretches over lava',
         'Shore Strife': 'a long, narrow island loop with two bridges across the sea',
         'Jungle Jostle': 'a twisting jungle course past a river and lake',
         'Temple Heat': 'a maze of blue stone corridors inside a temple surrounded by lava',
         'Wild Wilderness': 'a winding grassland course with a hairpin at the far end',
         'Frosty Feud': 'an ice course shaped like a stadium, with long straights beside icy water',
         'Vine Rush': 'a jungle course along a river, crossing it twice',
         'Speedy Show': 'a square stone course over lava with a temple at the far end',
         'Reef Encounter': 'a winding coastal course past a reef and a wooden pier',
         'Lava Dispute': 'a temple course weaving between stone pillars on an island in lava',
         'Frantic Beach': 'a large loop around a beach island',
         'Prairie Dash': 'a long, winding course across the prairie',
         'Icy Passage': 'a winding snowfield course with a long bridge'}
cup_of = {}
for ci, (cn, cl, _) in enumerate(cups):
    for pos, c in enumerate(cl):
        cup_of[c] = (cn, pos + 1)
for c in range(16):
    name, lv, _ = courses[c]
    rname = courses[c + 16][0]
    oc = objcount(lv)
    cn, pos = cup_of[c]
    rcn, rpos = cup_of[c + 16]
    text = """'''%s''' is a race course in %s. It is the %s course of the [[%s]]. Flown in reverse, the same course becomes '''%s''', the %s course of the [[%s]].

== In the game ==
%s is %s. Like every race in the game it lasts three laps. Along the way the course holds %d [[Barrel|item barrels]], %d [[Zipper|zippers]]%s, a set of [[KONG Letters]] and six [[Coin|coins]] for [[Cranky Challenge]].

== Technical details ==
%sThe course is level %d of the game's 33 level slots.
{| class="wikitable"
! Item !! Count
|-
| Item barrels (''powerup'') || %d
|-
| Zippers (''booster'', ''booster_blue'', ''booster_autopilot'') || %d, %d, %d
|-
| KONG letters (''kong'') || %d
|-
| Coins (''silvercoin'') || %d
|-
| Target balloons (''balloon'') || %d
|-
| Starting positions || %d
|-
| Lap checkpoints || %d
|-
| Computer racers' path (nodes) || %d
|}
""" % (name, G, ['first', 'second', 'third', 'fourth'][pos - 1], cn, rname, ['first', 'second', 'third', 'fourth'][rpos - 1], rcn,
       name, THEME[name], oc.get('powerup', 0), oc.get('booster', 0) + oc.get('booster_blue', 0) + oc.get('booster_autopilot', 0),
       (' and %d lava bubbles' % oc['lava_bubble']) if oc.get('lava_bubble') else '', tech_note(), lv,
       oc.get('powerup', 0), oc.get('booster', 0), oc.get('booster_blue', 0), oc.get('booster_autopilot', 0), oc.get('kong', 0),
       oc.get('silvercoin', 0), oc.get('balloon', 0), oc.get('start_pos', 0), checkpoints(lv), path_nodes(lv))
    if name == 'Shore Strife':
        text += "\nShore Strife's ground tiles (recoloured) and its sky colours are reused from an earlier (2001) version of the game.\n"
    elif name in ('Reef Encounter',):
        text += "\nIts sky colours are reused from the beach courses of an earlier (2001) version of the game.\n"
    elif name in ('Plain Pursuit', 'Wild Wilderness', 'Prairie Dash'):
        text += "\nIts sky colours are reused from the lava courses of an earlier (2001) version of the game.\n"
    page(name, text, ['%s courses' % GAME])
    page(rname, "#REDIRECT [[%s]]\n" % name, [])
for ci, (cn, cl, _) in enumerate(cups):
    team = 'Team Kong and Team Cranky' if ci < 4 else 'Team Krem'
    lst = '\n'.join('# [[%s]]%s' % (courses[c][0] if c < 16 else courses[c][0], '' if c < 16 else ' (reverse of [[%s]])' % courses[c - 16][0])
                    for c in cl)
    page(cn, """The '''%s''' is one of the eight cups in %s, raced by %s.

== In the game ==
A cup is four races in a row; racers score points by finishing position, and the overall result decides the trophy: [[Trophies in Diddy Kong Pilot (2003)|Bronze, Silver, Gold or Platinum]]. The courses are:
%s

== Technical details ==
%sThe cup is entry %d of the cup table at <code>0x08051654</code> (six words per cup: name, four course numbers, an ordering value).
""" % (cn, G, team, lst, tech_note(), ci), ['%s cups' % GAME])

BOSS = sorted({courses[c][0] for c in range(36, 48)})
for b in BOSS:
    lvls = [courses[c][1] for c in range(36, 48) if courses[c][0] == b]
    page(b, """'''%s''' is one of the four boss courses in %s.

== In the game ==
After a good result in a cup, the player can take on the cup's boss in a one-on-one race on a dedicated course. The boss attacks with weapons of its own. Beating all four bosses completes the game for the chosen team.

== Technical details ==
%sThe course exists three times, as levels %s. All boss levels share one set of checkpoints, track edges and camera paths, and each has its own 188-node path for the boss and the player. The ROM also holds eleven unused copies of the shared set. Items come from boss tables of their own (<code>weaponbossInit</code>), one per pair of bosses and all four the same: whoever leads gets a [[Zinger]], three Zingers, [[Rambi]] or the [[Wrench Barrel]], and whoever is behind gets a [[Pink Buzz]], three of them, a [[TNT Barrel]], Rambi or the Wrench Barrel. Rambi and the Wrench Barrel only work for the player. The boss also fires a shot of its own, faster on the first difficulty setting than on the third.
""" % (b, G, tech_note(), ', '.join(str(x) for x in lvls)), ['%s courses' % GAME])
for c in range(32, 36):
    name, lv, _ = courses[c]
    oc = objcount(lv)
    page(name, """'''%s''' is one of the four [[Battle]] arenas in %s.

== In the game ==
An enclosed arena for multiplayer battles, with item barrels scattered around it%s. Racers fight with items and their guns until they are knocked out of the battle.

== Technical details ==
%sLevel %d. The arena has %d item barrels, %d starting positions and no lap checkpoints.
""" % (name, G, ', and TNT launchers fire barrels on their own' if oc.get('tnt_launcher') else '', tech_note(), lv,
       oc.get('powerup', 0), oc.get('start_pos', 0)), ['%s courses' % GAME])

# ----------------------------------------------------------------- modes --
MODES = {
    'Cups (Diddy Kong Pilot)': ("The main single-player mode. The player picks a team and a character, then races a cup of four courses against computer opponents. A strong overall result unlocks the cup's boss race, and Cranky has something to say about every outcome.",
                                "Flow (front end states): character select, cup select, race, scoreboard, FINISHED banner and, when a cup is won, the trophy screen and the credits picture."),
    'Time Trial': ("A solo race against the clock on any course. The best times are saved, and the player can enter initials for a record. In this prototype no clock is shown during the race: the lap and race times only appear on the time sheet afterwards. Initials are three characters from A to Z and 0 to 5; A enters one and, after the third, confirms, and B deletes one.",
                   "Character select, track select, race, time sheet and name entry. The race monitor object counts frames from GO and stores the count at the end of each lap; the time sheet prints the first mark as Lap 1, the differences as Laps 2 and 3, and the third mark as the Race time. The race HUD has no object that shows the count, and no sprite set with all ten digits. The game also records the player's inputs during a time trial, one byte per frame for up to three minutes, to replay the best run as a ghost. The initials screen offers 32 symbols because the three initials are stored in 5 bits each."),
    'Cranky Challenge': ("A one-on-one race against Cranky Kong. Cranky hides six coins on the course, and the player must both collect all of them and beat him to the finish line.",
                         "Cranky Challenge has its own item table (see [[Barrel]]) with odds for two positions: the racer in front gets a [[Blue Buzz]] from 10 in 100 barrels, the one behind from 35. Every race course places six ''silvercoin'' objects."),
    'VS. Mode': ("A multiplayer race for two to four players, using a link cable.",
                 "Separate item tables are used for two, three and four players; in this build all three hold the same odds as the cups (see [[Barrel]])."),
    'Battle': ("A multiplayer mode in which players fight in one of four arenas: [[Jungle Jig]], [[Sunset Scrap]], [[Ice Escapade]] and [[Beach Brawl]].",
               "Battle arenas are levels 21 to 24. Separate item tables are used for two, three and four players. None of them gives a [[Blue Buzz]], and with two players there is no [[Wrench Barrel]] either."),
}
for m, (play, tech) in MODES.items():
    page(m, """'''%s''' is a game mode in %s.

== In the game ==
%s

== Technical details ==
%s%s
""" % (m.replace(' (Diddy Kong Pilot)', ''), G, play, tech_note(), tech), ['%s modes' % GAME])

page('Trophies in Diddy Kong Pilot (2003)', """When a [[Cups (Diddy Kong Pilot)|cup]] is completed well enough, %s awards a trophy, shown on the "KONGRATULATIONS / You won" screen:
* The Bronze Cup
* The Silver Cup
* The Gold Cup
* The Platinum Cup

The trophy depends on the overall result of the four races.
""" % G)

page('Options (Diddy Kong Pilot)', """The '''Options''' menu of %s is opened from the title screen. It lists six entries, but in this prototype only some of them do what their names say; the others are wired to screens the developers wanted to reach quickly.

{| class="wikitable"
! Entry !! What it does in the prototype
|-
| Language || Opens the language list: English, Français, Deutsch, Italiano, Español. The choice is saved. (Most text is the same in every language in this build, and the list itself shows "Fran ais" and "Espa ol"; see [[Diddy Kong Pilot (2003) glitches]].)
|-
| Sound || Opens the screen for entering three initials, normally seen after a record in [[Time Trial]]. There is no sound screen.
|-
| Secret || A cheat: it unlocks everything at once and returns to the title screen. Afterwards the game asks for a team and a difficulty before the mode menu, and all of a team's characters can be picked.
|-
| Multiplayer Weapons || Opens the "YOU WIN" screen shown after beating a boss.
|-
| Ghost || Opens the credits.
|-
| Clear Scores || Resets the saved progress and records at once, without asking, and returns to the title screen.
|}

Up and Down move through the list (Select also moves down and wraps around), A or Start confirms, and B goes back. A small "22" in the top-left corner of the options and language screens is the build's version number.

== Technical details ==
%sThe options and language screens are one list screen (<code>fe_options_init</code>, <code>fe_options_process</code>) with two modes; a table gives each mode its title, its list of text entries and their number (six and five). After the fade-out, the options list jumps through a table of six code addresses: Language and Sound call the front end's flow controller with tokens 1 and 2, which open the language list and <code>fe_name_init</code>; Secret fills the twelve saved cup results with the values 1 to 4 in turn, marks the twelve matching entries as available and sets two unlock bits; Multiplayer Weapons and Ghost use tokens 4 and 5, which open <code>fe_boss_win_init</code> and <code>fe_credits_screen_init</code>; Clear Scores calls <code>save_defaults</code> and <code>save_write</code>. The "22" is the constant <code>0x16</code>, also the version byte of the save format, drawn every frame.

The game does contain what real versions of these entries would need: functions for a master volume and a music/effects balance (three of the four are never called), a complete [[Time Trial]] ghost recorder, and item tables for the multiplayer modes.
""" % (G, tech_note()))

page('Debug menu (Diddy Kong Pilot)', """%s still contains a '''debug menu''' from its development. Nothing in the finished flow of the game opens it, so it cannot be reached by playing; it has to be started with a patch or from an emulator's memory editor.

The menu is drawn as plain text over a picture that appears nowhere else in the game: a beach with the winged ''Diddy Kong Pilot'' logo. Up and Down move a square cursor through nine lines:

{| class="wikitable"
! Line !! What it does
|-
| Level || Chooses one of 20 entries with A and B, and starts a race with Start. The list uses older course names (for example "Jungle Rush"), and its last four entries are placeholders called "Newtest". It sets only the level and not the course, and the colours, the sky and the name card belong to the course, so every level is drawn in Steamy Swoop's colours under its name card. The last four entries reach the four boss levels but start them as ordinary races, which shows garbage.
|-
| Player || Changes the player's character among all nine.
|-
| Cups scoreboard || Opens the "FINAL TIMES" table shown after a cup.
|-
| Flyby || Plays the camera flight over the current course.
|-
| Edit Flyby || Starts the course in an editor mode for those camera flights.
|-
| New Frontend || Opens the normal title screen. The name suggests the debug menu was the game's earlier front end.
|-
| Cup Win || Opens an unused cup podium scene (see [[Unused content in Diddy Kong Pilot (2003)]]).
|-
| Volume || Sets the volume from -4 to 4 with Left and Right and plays a test sound.
|-
| Play Mode || Switches between Normal and Reverse.
|}

== Technical details ==
%sThe menu is <code>debug_menu_init</code> at <code>0x0800271C</code> with its per-frame function <code>debug_menu_process</code>; no code or data in the ROM refers to either. Writing the address <code>0x0800271D</code> to the variable that holds the current screen's function (<code>0x03005670</code>) starts it. It loads its own palette, an 8-bit background and a 32 by 20 tile map, and prints with a debug font from Nintendo's development kit. The game's start-up code has a related leftover of its own: after the logo movie it checks the L button, and holding L forces the language screen even when a language is already saved.
""" % (G, tech_note()))

page('Unused content in Diddy Kong Pilot (2003)', """%s is a prototype, and its ROM holds a good deal that the game never shows.

== Screens ==
* A '''[[Debug menu (Diddy Kong Pilot)|debug menu]]''' with its own beach title picture.
* A '''cup podium''': the top three racers fly in one after another and land on a podium under a "CONGRATULATIONS" banner while two small sprites drift down. Only the debug menu opens it. When a cup is won, the game instead shows a plane towing a "FINISHED" banner and then a trophy screen. In the game the whole scene is garbled, although its graphics are complete: the code copies them from two bytes too far along, which shifts every tile by four pixels. Its animation is unfinished as well: each racer leaves its step again a few seconds after landing, so the podium ends up empty.
* An earlier '''logo intro''' with still pictures of the Nintendo and Rare logos; the game plays two short movies instead.
* A second copy of the team select screen's code.

== Courses and objects ==
* '''Level 25''': a level with a palette, tile sets and an object list but no track, so it cannot be raced.
* Actors with no place in the game: a plane, Diddy, a Kong and a pilot for an '''intro sequence''', a banana, and an empty "null" actor.
* Three sprite animations that no sprite uses.
* Eleven spare copies of the data shared by the boss courses.

== Text ==
* A second, joking version of the '''credits''', which opens with "Some Senior People" in place of "Executive Producers".
* Old course names in the debug menu's level list.

== Options ==
Most entries of the [[Options (Diddy Kong Pilot)|options menu]] are placeholders, although the game has working parts for them: volume and balance functions, a [[Time Trial]] ghost recorder, and separate item tables for the multiplayer modes.

== Technical details ==
%sA reference search over the whole ROM from its entry point (calls, branches, literal pools and pointers in data) finds 85 functions that nothing calls, about 11 KB, many of them from the C library, and about 109 KB of data that nothing refers to. The podium is <code>fe_cups_win_init</code>; its animation is a block of 25 tables of 430 frames (position, angle and scale for five sprites) at <code>0x08654D20</code>. Each racer's tables hold its own motion only for part of that time and repeat a neighbouring table for the rest, and the scene's frame counter runs to 499, past the end of the tables, which is why the racers leave the podium. The game also still prints debug messages through Nintendo's AGBPrint library on every screen change; emulators absorb them, but they keep the ROM from starting on flash cartridges.
""" % (G, tech_note()))

# ----------------------------------------------------------- the game --
page(GAME, """'''''Diddy Kong Pilot''''' (2003 build) is an unreleased prototype of a flying racing game by Rare for the Game Boy Advance. Players fly planes around three-lap courses, collect items from barrels and attack each other. Rare later reworked the game into ''Banjo-Pilot'' (2005).

== Gameplay ==
* [[Characters in Diddy Kong Pilot (2003)|Nine characters]] in three teams: [[Team Kong]], [[Team Krem]] and [[Team Cranky]].
* Modes: [[Cups (Diddy Kong Pilot)|Cups]], [[Time Trial]], [[Cranky Challenge]], [[VS. Mode]] and [[Battle]].
* An [[Options (Diddy Kong Pilot)|options menu]], most of whose entries are placeholders in this build.
* A hidden [[Debug menu (Diddy Kong Pilot)|debug menu]] and other [[Unused content in Diddy Kong Pilot (2003)|unused content]].
* [[Items in Diddy Kong Pilot (2003)|Items]]: [[Zinger]], [[Pink Buzz]], [[Blue Buzz]], [[TNT Barrel]], [[Rambi]], [[Wrench Barrel]].

== Courses ==
Sixteen race courses, each also flown in reverse under another name, four boss courses and four battle arenas.
{| class="wikitable"
! Cup !! Courses
%s
|}

== Technical details ==
%sThe ROM is 12,277,472 bytes. A matching disassembly exists: it rebuilds the ROM byte for byte and identifies nearly all of its contents (code, graphics, audio, two intro movies and every level's data). The game saves to a 512-byte EEPROM: the language, the progress through the cups, best times and one set of initials, with a checksum. Because the build still sends debug messages to a development cartridge, it runs in emulators but does not start from a flash cartridge without a patch.
""" % ('\n'.join('|-\n| [[%s]] || %s' % (cn, ', '.join('[[%s]]' % courses[c][0] for c in cl)) for cn, cl, _ in cups), tech_note()))

page('Diddy Kong Pilot (2003) glitches', """%s, being a prototype, has a few bugs.

== Endless buzzing ==
If a racer gets a zipper boost (from a [[Zipper]] or a [[TNT Barrel]]) while a [[Pink Buzz]] is attached to them, the buzz is destroyed but its "attached" sound starts again and never stops, so the buzzing plays for the rest of the race.

== Washed-out pause title ==
When a race is paused, the "PAUSE OPTIONS" heading is drawn in grey and white with a thin yellow edge, while the three choices below it are red and yellow.

== Missing letters in the language menu ==
In the language menu (Options, then Language), "Français" is shown as "Fran ais" and "Español" as "Espa ol": the letters ç and ñ are left blank.

== Technical details ==
%sThe Pink Buzz code (object class 22) destroys itself when its victim's zipper flag (<code>0x01000000</code>, also set by the TNT Barrel's boost) is set, but then falls through to the code that restarts the buzz sound when no sound is playing. Returning after the destroy call fixes it.

The menu text uses the game's own character codes, and each font has a glyph table giving the sprite frame and width of every code. The text does encode ç and ñ (codes <code>0x4B</code> and <code>0x4C</code>), but in the fonts' glyph tables both codes have frame <code>0xFF</code>, which the drawing routine (<code>fe_text_draw</code>) skips while still advancing by the letter's width; the fonts have no ç or ñ glyph at all.

The pause menu has no palette of its own. It is drawn with the palette of the race display (the lap counter and position number), whose last three colours are the white and greys of the course map; the heading's letters use exactly those three.
""" % (G, tech_note()))

for t, body in pages.items():
    open(os.path.join(OUT, fname(t)), 'w').write(body)
print(len(pages), 'pages')

open(os.path.join(OUT, 'README.md'), 'w').write("""# Wiki articles

Encyclopedia articles about the subjects of the 2003 build of *Diddy Kong
Pilot*: its characters, teams, items, courses, cups, modes and bugs, one
article per file. Each file is **MediaWiki wikitext** (the `.md` extension is
only for convenience): paste it into an edit box on a MediaWiki-based wiki.

Every article has two parts:

* **In the game**: what the subject is and how it plays, for any game wiki.
* **Technical details**: values, addresses and how the game does it, from
  this repository's disassembly and from tests in an emulator.

They use plain wikitext only (wikitables, links, categories), no templates or
images, so they work on any wiki; add the target wiki's own infoboxes and
screenshots there. Links between the articles use the file titles, and the
reverse-course names are redirects to their course.

`tools/wiki.py` regenerates them (it reads `baserom.gba` and the extracted
assets, so run `make extract` first). The articles are original writing based
on this repository's research and are released under CC0 like the rest of
the repository.
""")
