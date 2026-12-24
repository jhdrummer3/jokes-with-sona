The jokes in Jokes with Sona, one file per category.

The first line of each file:
  # id | Category name | who | what it is about
"who" is kids (everyone), family (everyone, a little older), or adult
(grown-up humor: only shown when Grown-up jokes is turned on in Settings).

Then one joke per line:
  setup | punchline         the punchline waits until you ask for it
  a one-liner               no | : the whole joke is said at once
Knock-knock jokes (knock_knock.txt) are written as:
  name | punchline
and the app tells them the knock-knock way: Knock knock! Who's there?
Name. Name who? Punchline.

Blank lines and lines starting with # are skipped.
After changing a file, run: python3 tools/make_data.py
It checks for repeats and writes src/joke_data.nvgt.

Every joke here was written for Jokes with Sona or is an old folk joke
that has been told for generations; none is copied from a book or site.
No jokes about disability, race, religion or anyone's looks.
