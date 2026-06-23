import xml.etree.ElementTree as ET
import json

print("Parsing XML...")
tree = ET.parse("kanjidic2.xml")
root = tree.getroot()
print(f"  Root tag: {root.tag}")
print(f"  Found {len(root.findall('character')):,} character elements")

by_grade = {
    "1": [], "2": [], "3": [], "4": [], "5": [], "6": [],  # elementary
    "8": [],   # secondary joyo
    "9": [],   # jinmeiyo (names)
    "10": [],  # jinmeiyo variant
    "other": [],  # no grade / rare / classical
}

no_misc = 0
no_grade = 0
grade_counts = {}

for i, character in enumerate(root.findall("character")):
    if i % 5000 == 0:
        print(f"  {i:,} processed...")

    literal_el = character.find("literal")
    if literal_el is None: continue
    literal = literal_el.text

    misc = character.find("misc")
    if misc is None:
        no_misc += 1
        by_grade["other"].append(literal)
        continue

    grade_el = misc.find("grade")
    if grade_el is None:
        no_grade += 1
        by_grade["other"].append(literal)
        continue

    grade = grade_el.text
    grade_counts[grade] = grade_counts.get(grade, 0) + 1

    if grade in by_grade:
        by_grade[grade].append(literal)
    else:
        print(f"  Unexpected grade value: {grade!r} on {literal}")
        by_grade["other"].append(literal)

print(f"\nDone.")
print(f"  {no_misc:,} entries missing <misc>")
print(f"  {no_grade:,} entries missing <grade> → bucketed as 'other'")
print(f"\nGrade breakdown (raw values from kanjidic2):")
for grade, count in sorted(grade_counts.items(), key=lambda x: x[0].zfill(3)):
    print(f"  grade {grade}: {count} kanji")
print(f"  other/no grade: {len(by_grade['other'])} kanji")
print(f"\nFinal buckets:")
for bucket, kanji in by_grade.items():
    print(f"  {bucket}: {len(kanji)} kanji")

print("\nSample per bucket:")
for bucket, kanji in by_grade.items():
    print(f"  {bucket}: {''.join(kanji[:20])}")

print("\nSaving kanji_by_grade.json...")
with open("kanji_by_grade.json", "w") as f:
    json.dump(by_grade, f, ensure_ascii=False)
print("Done.")
