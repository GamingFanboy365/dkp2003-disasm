The '''Options''' menu of ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' is opened from the title screen. It lists six entries, but in this prototype only some of them do what their names say; the others are wired to screens the developers wanted to reach quickly.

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
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

The options and language screens are one list screen (<code>fe_options_init</code>, <code>fe_options_process</code>) with two modes; a table gives each mode its title, its list of text entries and their number (six and five). After the fade-out, the options list jumps through a table of six code addresses: Language and Sound call the front end's flow controller with tokens 1 and 2, which open the language list and <code>fe_name_init</code>; Secret fills the twelve saved cup results with the values 1 to 4 in turn, marks the twelve matching entries as available and sets two unlock bits; Multiplayer Weapons and Ghost use tokens 4 and 5, which open <code>fe_boss_win_init</code> and <code>fe_credits_screen_init</code>; Clear Scores calls <code>save_defaults</code> and <code>save_write</code>. The "22" is the constant <code>0x16</code>, also the version byte of the save format, drawn every frame.

The game does contain what real versions of these entries would need: functions for a master volume and a music/effects balance (three of the four are never called), a complete [[Time Trial]] ghost recorder, and item tables for the multiplayer modes.

[[Category:Diddy Kong Pilot (2003)]]
