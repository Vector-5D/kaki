import json, csv

print("Loading English sentences...")
eng = {}
with open("eng_sentences.tsv") as f:
    for row in csv.reader(f, delimiter="\t"):
        eng[row[0]] = row[2]
print(f"  {len(eng):,} English sentences loaded")

print("Loading links...")
links = {}
with open("links.csv") as f:
    for row in csv.reader(f, delimiter="\t"):
        if row[0] not in links:
            links[row[0]] = row[1]
print(f"  {len(links):,} links loaded")

print("Loading Japanese sentences and pairing...")
pairs = []
no_link = 0
no_eng = 0
with open("jpn_sentences.tsv") as f:
    for i, row in enumerate(csv.reader(f, delimiter="\t")):
        if i % 10000 == 0:
            print(f"  {i:,} rows processed, {len(pairs):,} pairs so far...")
        jpn_id, _, jp = row[0], row[1], row[2]
        eng_id = links.get(jpn_id)
        if not eng_id:
            no_link += 1
            continue
        en = eng.get(eng_id, "")
        if not en:
            no_eng += 1
            continue
        pairs.append((jp, en))

print(f"\nDone.")
print(f"  {len(pairs):,} matched pairs")
print(f"  {no_link:,} Japanese sentences with no link")
print(f"  {no_eng:,} links pointing to missing English sentence")

print("\nSample output:")
for jp, en in pairs[:5]:
    print(f"  {jp}")
    print(f"  → {en}")

print("\nSaving sentences.json...")
with open("sentences.json", "w") as f:
    json.dump(pairs, f, ensure_ascii=False)
print("Done.")
