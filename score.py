# Compare Tesseract's text for page 43 with the correct (gold) text.

gold = open("p43_gold.txt", encoding="utf-8").read()
ocr = open("p43_ocr.txt", encoding="utf-8").read()

print("gold length:", len(gold))
print("ocr length:", len(ocr))


def edit_distance(a, b):
    """Fewest single-character inserts, deletes and replaces to turn a into b."""
    rows = len(a) + 1
    cols = len(b) + 1
    table = [[0] * cols for _ in range(rows)]

    for i in range(rows):
        table[i][0] = i          # delete all i letters
    for j in range(cols):
        table[0][j] = j          # insert all j letters

    for i in range(1, rows):
        for j in range(1, cols):
            if a[i - 1] == b[j - 1]:
                cost = 0
            else:
                cost = 1
            table[i][j] = min(
                table[i - 1][j] + 1,         # delete
                table[i][j - 1] + 1,         # insert
                table[i - 1][j - 1] + cost,  # keep or replace
            )

    return table[rows - 1][cols - 1]


# Small checks with answers we can work out by hand.
assert edit_distance("ramudu", "ramadu") == 1
assert edit_distance("varaku", "vajanu") == 2
assert edit_distance("pampa", "pamp") == 1
assert edit_distance("", "telugu") == 6

edits = edit_distance(gold, ocr)
print("edits:", edits)
print(f"CER: {edits / len(gold):.1%}")


def words(text):
    """Split on spaces and remove punctuation from the ends of each word."""
    return [w.strip(".,;:!?\"'()") for w in text.split()]


ocr_words = set(words(ocr))

# ఱ is the old letter RRA, ఁ is the half-circle arasunna.
for name, letter in [("RRA U+0C31", "ఱ"), ("arasunna U+0C01", "ఁ")]:
    old_words = [w for w in words(gold) if letter in w]
    found = [w for w in old_words if w in ocr_words]
    print(f"{name}: {len(found)}/{len(old_words)} words kept")
