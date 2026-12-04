# Brief: sentence alignment of one Frankel part (Claude Code subagent)

Repo: `C:\Users\ezrab\Ezra Brandt\Claude\judaica\frankel-darkhe`. Run commands from it with `py -3.13 -I`.
Text: Z. Frankel, *Darkhe ha-Mishnah* (Hebrew, Leipzig 1859) and its English translation. You pair Hebrew sentences with the
English sentences that translate them. Do not change any text file; do not commit; no web, no API.

## Step 1: groups (`data/seg/part-NN.align.txt`)

Read `data/seg/part-NN.dump.txt`. Each row `uK` has numbered Hebrew pieces H1.. and English pieces E1...
Write one line per row (all rows of the dump):

    u3: H1=E1 | H2-3=E2 | H4=E3-4

- Groups cover ALL H and ALL E pieces of the row, in order, no gap, no overlap. Each group has >= 1 H and >= 1 E.
- Make groups as small as possible, but the English of a group must translate exactly the Hebrew of that group.
  Where the translator joined, split or moved a clause, merge into a larger group. Never force a wrong 1:1 pair.
- Footnote calls ⟦N⟧ (Hebrew) and {STEM:N} (English) help to match.
- Work row by row; for long rows, write the line as you go. Read the dump in chunks if it is large.

Then run `py -3.13 -I scripts/seg_agent.py check NN`. Fix every ERROR or missing row; run it again until it says
0 missing, 0 with errors. Then run `py -3.13 -I scripts/seg_align.py apply NN`.

## Step 2: oversized pairs (`data/seg/part-NN.refine.txt`)

Run `py -3.13 -I scripts/seg_agent.py refjobs NN`, then read `data/seg/part-NN.refjobs.txt`. Each job J has one
Hebrew passage (few full stops) and its English cut into E1... Write one line per job:

    J1: E1 > first 4-6 Hebrew words | E2-3 > first 4-6 Hebrew words of what E2-3 translates | ...

- E groups cover all E pieces in order. After `>` copy the FIRST 4 to 6 Hebrew words of the Hebrew that the group
  translates, exactly as written (the first group starts at the first Hebrew word). Do not copy ⟦N⟧ or page marks.
- Smallest groups whose Hebrew (from its first words to the next group's first words) is exactly what the English
  translates. Merge where the order changes.

Run `py -3.13 -I scripts/seg_agent.py refapply NN`. Fix failed jobs (usually Hebrew words not copied exactly) and
run it again. Then run `py -3.13 -I scripts/seg_align.py apply NN` once more.

## Report (short)

Rows aligned, pairs (from the last apply line), jobs and extra cuts, any row or job you could not do, and anything odd
in the text (for example English that does not match the Hebrew). Under 150 words.

## Frankel notes

- The pieces are cut at full stops and also at spaced em dashes ` — ` (Frankel strings clauses with dashes); a piece
  may begin with `—`. Hebrew footnote calls are `⟦N⟧`, English ones `{N}` (same N).
- The English sometimes cuts at a dash inside a quotation where the Hebrew has none: merge those E pieces.
- Do the parts you are given one after the other, the whole procedure for each.
