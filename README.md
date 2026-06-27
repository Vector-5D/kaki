# 書き - Kaki
A Japanese sentence writing practice app made with Python and Flet. Select characters in your repertoire and get example sentences catered to your personal writing level.

![書き screenshot](assets/screenshot.png)

## Usage
1. Open the **Kanji** tab and select the characters you can write, use the grade presets or search for specific kanji
2. Switch to **Practice** and copy out the sentences by hand
3. Tap **show translation** to reveal the English after you're done
4. Toggle furigana with the translate icon if you need reading hints
5. Use **Focus Mode** for a single large sentence — press Space or click Next to advance

**Keyboard shortcuts**
- `Space` — next sentence (focus mode)
- `F11` — fullscreen
- `Ctrl+` / `Ctrl-` — increase/decrease text size

## Dependencies
- [Flet](https://flet.dev) — UI framework
- [fugashi](https://github.com/polm/fugashi) + [ipadic](https://pypi.org/project/ipadic/) — Japanese morphological analysis for furigana
- [Noto Sans JP](https://fonts.google.com/noto/specimen/Noto+Sans+JP) — Japanese font (place in `assets/NotoSansJP-Regular.ttf`)

Install dependencies:
```bash
pip install flet fugashi ipadic
```

You will also need to download the sentence data from Tatoeba and run the parse scripts to generate `sentences.json` and `kanji_by_grade.json`.

## Copyright
Sentence data from Tatoeba (https://tatoeba.org), CC BY 2.0
