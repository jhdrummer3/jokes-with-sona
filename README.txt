Jokes with Sona, version 1.4.0
Hundreds of talking jokes, from knock-knock jokes for kids to grown-up humor
For Windows (NVDA), Linux and Sona (Linda or Orca), and Android (TalkBack)
Made with NVGT (NonVisual Gaming Toolkit)
Primary owners: Joshua Hildebrand and Carol Weeks

WHAT IT IS
----------
1196 jokes in 22 categories. Each joke is told one part at a time: you hear
the setup, take a moment to guess, and press Enter for the punchline. A
rimshot plays after the punchline: ba-dum-tss.

Everything is spoken through your screen reader. People who can see get
big text on a card, and can click or tap the menus and the buttons under
each joke.

WHEN IT OPENS
-------------
Every time you open it, Sona greets you with a different funny welcome,
like: Every operating system needs a sense of humor, so Sona got one.
And always the motto: Jokes with Sona, because everyone needs a laugh.

THE JOKES
---------
Jokes for kids (426): Knock-Knock Jokes, Animal Jokes, School Jokes, Food
Jokes, Riddles, and Holiday and Season Jokes (Christmas, New Year, Valentine's Day, Easter, the Fourth of July, Halloween, Thanksgiving and more).
Jokes for everyone (599): Dad Jokes and Puns, One-Liners, Science and
Space, Computers and Technology, Work and Office, Doctor Doctor, Sports
Games and Music, Musicians Bands and Choirs (music theory, drummers, piano, band life
and choir rehearsal), Every Kind of Music (rock, country, jazz,
classical, rap, opera, blues, metal, bluegrass, gospel and more), Words Money and Everyday Life, and Country and Redneck
Jokes (you might be a redneck if...).
Grown-up jokes (171): Marriage Dating and Romance, Getting Older, Walks Into
a Bar, Grown-Up Humor, and Bedroom Humor (sex jokes and cheeky double
meanings). These are off until you say you are 18 or older.

Every joke was written for Jokes with Sona or is an old folk joke. There are
no jokes about disability, race, religion or anyone's looks.

THE MAIN MENU
-------------
Tell me a joke: jokes from the whole book in a mixed order, new ones first.
Joke of the day: a new joke every day, the same for everyone. Never a
grown-up joke.
Jokes for kids, Jokes for everyone, Grown-up jokes: choose a category, or
Mix them all. A category starts at the first joke you haven't heard.
My favorites: the jokes you marked with F.
My jokes: type in jokes of your own. Add a joke asks for the setup, then
the punchline (leave it empty for a one-liner), then whether it is for
everyone or grown-ups only. You can hear them, change them or delete them,
and they also come up in Tell me a joke and Search. They are kept in
my_jokes.txt in the app's settings folder. On a phone this needs a keyboard.
Search: type a word, like pizza or teacher. On a phone, choose a topic.
Settings: grown-up jokes on or off, the punchline waits for you or comes
by itself after a pause, the rimshot on or off, volume, and Start fresh,
which forgets which jokes you have heard.
How to use: all of this, one line at a time.

WHILE A JOKE IS TOLD
--------------------
Enter, Space or Down arrow: the punchline, then the next joke.
Right arrow: the next joke. Left arrow: the joke before.
Up arrow or R: hear it again.
F: add it to your favorites, or take it out.
C: copy the joke, so you can paste it in a message.
P: which joke this is. S: the joke menu.
Home and End: the first and the last joke. Escape: go back.
Knock-knock jokes are told the knock-knock way: Knock knock! Enter for
Who's there, and Enter again for the punchline.
In any menu, S says how many jokes you have heard.

ON A PHONE
----------
Swipe to move through choices and double tap to choose. While a joke is
told, double tap for the punchline and the next joke, swipe right for the
next joke, left for the one before, and up to hear it again. Tap and hold
for the joke menu, with favorites and copy. Press Back to go back.
Three-finger double tap chooses where speech goes: automatic, always
TalkBack, or always the phone's own voice.

INSTALLING
----------
Sona and other Linux: run sona/install-local.sh. Jokes with Sona appears in
the menu under Games. Daily Updater keeps it up to date.
Windows: unzip JokesWithSona-Windows.zip and run JokesWithSona.exe.
Android: install JokesWithSona.apk.

Your favorites, the jokes you have heard and your settings are kept in
the SonaGroop/JokesWithSona folder of your user settings.

FOR MAKERS
----------
The jokes are in the jokes folder, one file per category. After changing
them, run: python3 tools/make_data.py
It checks for repeats and builds src/joke_data.nvgt.
Self-test: nvgt tests/test_jokes.nvgt
Hidden-screen test on Linux: tests/linux_check.sh
Sounds are made by tools/generate_sounds.py, 24-bit 48 kHz WAV.

License: GNU Affero General Public License, version 3 or later. See LICENSE.
