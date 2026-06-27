"""
書き (Kaki) — Japanese Writing Practice
"""

import flet as ft
import random
import json
import os
import fugashi
import ipadic
from sentences_data import (
    filter_sentences, get_kanji_in_sentence, SENTENCES
)

_tagger = fugashi.GenericTagger('-r /dev/null -d ' + ipadic.DICDIR)

def _kata_to_hira(text: str) -> str:
    return ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ン' else c for c in text)

def get_furigana(text: str):
    """Return list of (original, reading) tuples. Reading is None for kana/punct."""
    result = []
    for word in _tagger(text):
        orig = word.surface
        has_kanji = any(ord(c) >= 0x4e00 and ord(c) <= 0x9fff for c in orig)
        reading = None
        if has_kanji and len(word.feature) > 7 and word.feature[7] != '*':
            reading = _kata_to_hira(word.feature[7])
        result.append((orig, reading))
    return result

APP_DIR = os.path.dirname(__file__)
SAVE_FILE = os.path.join(APP_DIR, "known_kanji.json")
KANJI_FILE = os.path.join(APP_DIR, "kanji_by_grade.json")

# Palette
BG = "#0d0d0d"
SURFACE = "#1a1a1a"
SURFACE2 = "#26262680"
BORDER = "#474747"
ACCENT = "#ff9800"
MUTED = "#808080"
TEXT = "#dcdcdc"
GREEN = "#4caf50"
RED = "#f44336"
TILE_ON = "#332000"
TILE_OFF = "#1a1a1a"

GRADE_LABELS = {
    "1": "Grade 1",
    "2": "Grade 2",
    "3": "Grade 3",
    "4": "Grade 4",
    "5": "Grade 5",
    "6": "Grade 6",
    "8": "Secondary",
    "9": "Names I",
    "10": "Names II",
    "other": "Other",
}
GRADE_ORDER = ["1", "2", "3", "4", "5", "6", "8", "9", "10", "other"]


# Persistence
def load_known_kanji() -> set:
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE) as f:
                return set(json.load(f).get("kanji", []))
        except Exception:
            pass
    return set()


def save_known_kanji(kanji: set):
    with open(SAVE_FILE, "w") as f:
        json.dump({"kanji": sorted(kanji)}, f, ensure_ascii=False)


def load_kanji_by_grade() -> dict:
    if os.path.exists(KANJI_FILE):
        with open(KANJI_FILE) as f:
            return json.load(f)
    return {}


def main(page: ft.Page):
    page.title = "書き — Japanese Writing Practice"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = BG
    page.padding = 0
    page.fonts = {
        "NotoJP": "assets/NotoSansJP-Regular.ttf"
    }

    # State
    known_kanji: set = load_known_kanji()
    kanji_by_grade: dict = load_kanji_by_grade()
    current_tab = [0]  # 0=practice, 1=picker
    active_grade = [GRADE_ORDER[0]]
    focus_mode = [False]
    furigana_mode = [False]
    font_scale = [1.0]
    current_picks = []

    # Forward declaration for the sidebar toggle
    sidebar = ft.Ref[ft.Container]()

    def toggle_sidebar(e):
        if sidebar.current:
            sidebar.current.visible = not sidebar.current.visible
            page.update()

    menu_btn_practice = ft.IconButton(icon=ft.Icons.MENU_ROUNDED, icon_color=MUTED, tooltip="Toggle Sidebar",
                                      on_click=toggle_sidebar)
    menu_btn_picker = ft.IconButton(icon=ft.Icons.MENU_ROUNDED, icon_color=MUTED, tooltip="Toggle Sidebar",
                                    on_click=toggle_sidebar)

    # PRACTICE VIEW
    practice_col = ft.Column(scroll=ft.ScrollMode.AUTO, spacing=0, expand=True)
    no_sent_msg = ft.Text("No matching sentences — add more kanji.", color=MUTED, size=14)
    sent_count_lbl = ft.Text("", size=12, color=MUTED)

    def toggle_focus(e):
        focus_mode[0] = not focus_mode[0]
        focus_btn.icon_color = ACCENT if focus_mode[0] else MUTED
        refresh_sentences()
        page.update()

    focus_btn = ft.IconButton(
        icon=ft.Icons.CENTER_FOCUS_STRONG_ROUNDED,
        icon_color=MUTED,
        tooltip="Focus Mode (1 sentence)",
        on_click=toggle_focus
    )

    def toggle_furigana(e):
        furigana_mode[0] = not furigana_mode[0]
        furigana_btn.icon_color = ACCENT if furigana_mode[0] else MUTED
        rebuild_cards()
        page.update()

    furigana_btn = ft.IconButton(
        icon=ft.Icons.TRANSLATE_ROUNDED,
        icon_color=MUTED,
        tooltip="Toggle furigana",
        on_click=toggle_furigana
    )

    def build_sentence_card(jp: str, en: str, index: int, is_focus: bool):
        show_furigana = furigana_mode[0]

        def build_furigana_row():
            items = get_furigana(jp)
            scale = font_scale[0]
            base = 46 if is_focus else 26
            font_size = int(base * scale)
            reading_size = max(10, int(font_size * 0.38))
            cells = []
            for orig, reading in items:
                has_kanji = any(ord(c) >= 0x4e00 and ord(c) <= 0x9fff for c in orig)
                cell = ft.Column([
                    ft.Text(
                        reading if reading else " ",
                        size=reading_size,
                        color=ACCENT if reading else ft.Colors.TRANSPARENT,
                        font_family="NotoJP",
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Text(
                        orig,
                        size=font_size,
                        color=ACCENT if has_kanji else TEXT,
                        weight=ft.FontWeight.W_600 if has_kanji else ft.FontWeight.NORMAL,
                        font_family="NotoJP",
                        text_align=ft.TextAlign.CENTER,
                    ),
                ], spacing=2, horizontal_alignment=ft.CrossAxisAlignment.CENTER, tight=True)
                cells.append(cell)
            return ft.Row(
                cells, wrap=True, spacing=2, run_spacing=8,
                alignment=ft.MainAxisAlignment.CENTER if is_focus else ft.MainAxisAlignment.START,
            )

        spans = []
        for ch in jp:
            if ord(ch) >= 0x4e00 and ord(ch) <= 0x9fff:
                spans.append(ft.TextSpan(ch, style=ft.TextStyle(color=ACCENT, weight=ft.FontWeight.W_600)))
            else:
                spans.append(ft.TextSpan(ch, style=ft.TextStyle(color=TEXT)))

        reveal_ref = ft.Ref[ft.Container]()
        reveal_btn_ref = ft.Ref[ft.TextButton]()

        def on_reveal(e, rr=reveal_ref, br=reveal_btn_ref):
            assert rr.current is not None
            assert br.current is not None
            rr.current.visible = True
            br.current.visible = False
            page.update()

        kanji_in = get_kanji_in_sentence(jp)

        # Adjust layouts based on Focus Mode
        font_size = int((46 if is_focus else 26) * font_scale[0])
        text_align = ft.TextAlign.CENTER if is_focus else ft.TextAlign.LEFT
        cross_align = ft.CrossAxisAlignment.CENTER if is_focus else ft.CrossAxisAlignment.START
        main_align = ft.MainAxisAlignment.CENTER if is_focus else ft.MainAxisAlignment.START

        kanji_tags = ft.Row(
            [ft.Container(
                content=ft.Text(k, size=12 if is_focus else 11, color=ACCENT),
                bgcolor=TILE_ON, border_radius=4,
                padding=ft.Padding(left=6, top=2, right=6, bottom=2),
            ) for k in sorted(kanji_in)],
            wrap=True, spacing=6 if is_focus else 4, run_spacing=4,
            alignment=main_align
        )

        return ft.Container(
            content=ft.Column([
                build_furigana_row() if show_furigana else ft.Text(spans=spans, size=font_size, font_family="NotoJP", selectable=True, text_align=text_align),
                kanji_tags,
                ft.Row([
                    ft.TextButton(
                        content=ft.Text("show translation"),
                        ref=reveal_btn_ref,
                        style=ft.ButtonStyle(color=MUTED), on_click=on_reveal,
                    ),
                    ft.Container(
                        ref=reveal_ref, visible=False,
                        content=ft.Text(en, size=15 if is_focus else 13, color=MUTED, italic=True,
                                        text_align=text_align),
                    ),
                ], vertical_alignment=ft.CrossAxisAlignment.CENTER, alignment=main_align),
                ft.Container(
                    visible=is_focus,
                    content=ft.ElevatedButton(
                        content=ft.Text("Next", size=16, weight=ft.FontWeight.W_600, color=MUTED),
                        style=ft.ButtonStyle(
                            bgcolor={"": "#2a2a2a"},
                            padding=ft.Padding(left=32, top=14, right=32, bottom=14),
                            shape=ft.RoundedRectangleBorder(radius=12),
                            elevation=0,
                        ),
                        on_click=refresh_sentences,
                    ),
                    padding=ft.Padding(left=0, top=8, right=0, bottom=0),
                ),
            ], spacing=12 if is_focus else 8, horizontal_alignment=cross_align),
            bgcolor=ft.Colors.TRANSPARENT if is_focus else SURFACE,
            border=None if is_focus else ft.Border.all(width=1, color=BORDER),
            border_radius=12 if not is_focus else 0,

            padding=32 if is_focus else 20,
            margin=ft.Margin.only(bottom=12),
        )

    def rebuild_cards():
        is_focus = focus_mode[0]
        practice_col.controls.clear()
        practice_col.alignment = ft.MainAxisAlignment.CENTER if is_focus else ft.MainAxisAlignment.START
        if not current_picks:
            practice_col.controls.append(no_sent_msg)
        else:
            for i, (jp, en) in enumerate(current_picks):
                practice_col.controls.append(build_sentence_card(jp, en, i, is_focus))

    def refresh_sentences(e=None):
        pool = filter_sentences(known_kanji)
        practice_col.controls.clear()

        is_focus = focus_mode[0]
        practice_col.alignment = ft.MainAxisAlignment.CENTER if is_focus else ft.MainAxisAlignment.START

        if not pool:
            practice_col.controls.append(no_sent_msg)
            sent_count_lbl.value = "0 sentences available"
        else:
            limit = 1 if is_focus else min(5, len(pool))
            current_picks.clear()
            current_picks.extend(random.sample(pool, limit))
            for i, (jp, en) in enumerate(current_picks):
                practice_col.controls.append(build_sentence_card(jp, en, i, is_focus))
            sent_count_lbl.value = f"{len(pool):,} sentences available"
        page.update()

    practice_view = ft.Column([
        ft.Container(
            content=ft.Row([
                ft.Row([
                    menu_btn_practice,
                    ft.Column([
                        ft.Text("Practice", size=22, weight=ft.FontWeight.W_700, color=TEXT),
                        sent_count_lbl,
                    ], spacing=2),
                ], spacing=8),
                ft.Row([
                    ft.Icon(ft.Icons.TEXT_FIELDS_ROUNDED, size=14, color=MUTED),
                    ft.Slider(
                        min=0.5, max=2.5, value=1.0,
                        divisions=20,
                        width=110,
                        active_color=ACCENT,
                        inactive_color=BORDER,
                        thumb_color=ACCENT,
                        on_change_end=lambda e: (
                            font_scale.__setitem__(0, round(e.control.value, 2)),
                            rebuild_cards(),
                            page.update()
                        ),
                    ),
                    furigana_btn,
                    focus_btn,
                    ft.IconButton(
                        icon=ft.Icons.REFRESH_ROUNDED, icon_color=ACCENT,
                        tooltip="New sentences", on_click=refresh_sentences,
                    )
                ], spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            padding=ft.Padding(left=0, top=0, right=0, bottom=16),
        ),
        practice_col,
    ], expand=True, scroll=ft.ScrollMode.AUTO)

    # ═══════════════════════════════════════════════════════════════════════
    # KANJI PICKER VIEW
    # ═══════════════════════════════════════════════════════════════════════
    grid_col = ft.Ref[ft.Column]()
    grade_count_lbl = ft.Ref[ft.Text]()
    picker_title = ft.Ref[ft.Text]()
    total_lbl = ft.Ref[ft.Text]()
    search_input = ft.Ref[ft.TextField]()

    grade_nav_btns: dict[str, ft.TextButton] = {}

    def tile_bgcolor(kanji):
        return TILE_ON if kanji in known_kanji else TILE_OFF

    def tile_color(kanji):
        return ACCENT if kanji in known_kanji else MUTED

    def build_grid(grade: str = None, show_limit: int = 500, search_query: str = ""):
        if grade:
            active_grade[0] = grade
        else:
            grade = active_grade[0]

        if search_query:
            query_chars = set(search_query)
            kanji_list = []
            for k_list in kanji_by_grade.values():
                for k in k_list:
                    if k in query_chars:
                        kanji_list.append(k)
            kanji_list = list(dict.fromkeys(kanji_list))
            display_title = "Search Results"
        else:
            kanji_list = kanji_by_grade.get(grade, [])
            display_title = GRADE_LABELS.get(grade, grade)

        for g, btn in grade_nav_btns.items():
            is_active = (g == grade) and not search_query
            btn.style = ft.ButtonStyle(
                color=ACCENT if is_active else MUTED,
                bgcolor={ft.ControlState.DEFAULT: TILE_ON if is_active else ft.Colors.TRANSPARENT},
            )

        tiles: list[ft.Control] = []
        display_list = kanji_list[:show_limit]

        for k in display_list:
            tile_ref = ft.Ref[ft.Container]()

            def on_tap(e, kanji=k, ref=tile_ref):
                assert ref.current is not None
                if kanji in known_kanji:
                    known_kanji.discard(kanji)
                else:
                    known_kanji.add(kanji)
                save_known_kanji(known_kanji)
                ref.current.bgcolor = tile_bgcolor(kanji)
                ref.current.content.color = tile_color(kanji)  # type: ignore
                _update_counts(kanji_list)
                page.update()

            tiles.append(
                ft.Container(
                    ref=tile_ref,
                    content=ft.Text(k, size=18, font_family="NotoJP", color=tile_color(k)),
                    bgcolor=tile_bgcolor(k),
                    border_radius=6,
                    border=ft.Border.all(1, BORDER),
                    width=44, height=44,
                    alignment=ft.Alignment(0, 0),
                    on_click=on_tap,
                    ink=True,
                )
            )

        selected_in_scope = sum(1 for k in kanji_list if k in known_kanji)

        assert grid_col.current is not None
        assert picker_title.current is not None
        assert grade_count_lbl.current is not None

        controls_to_show: list[ft.Control] = [
            ft.Row(controls=tiles, wrap=True, spacing=4, run_spacing=4)
        ]

        if len(kanji_list) > show_limit:
            controls_to_show.append(
                ft.Container(
                    content=ft.TextButton(
                        content=ft.Text(f"Load more... (Showing {show_limit} of {len(kanji_list)})"),
                        style=ft.ButtonStyle(color=ACCENT, bgcolor={ft.ControlState.DEFAULT: SURFACE2}),
                        on_click=lambda e: build_grid(grade, show_limit + 500, search_query)
                    ),
                    alignment=ft.Alignment(0, 0),
                    padding=ft.Padding(0, 20, 0, 20)
                )
            )

        grid_col.current.controls = controls_to_show
        picker_title.current.value = display_title
        grade_count_lbl.current.value = f"{selected_in_scope} / {len(kanji_list)} selected"
        _update_counts(kanji_list)
        page.update()

    def _update_counts(current_list: list):
        selected_in_scope = sum(1 for k in current_list if k in known_kanji)
        assert grade_count_lbl.current is not None
        assert total_lbl.current is not None

        grade_count_lbl.current.value = f"{selected_in_scope} / {len(current_list)} visible"
        total_lbl.current.value = f"{len(known_kanji):,} kanji total"

    def select_all_grade(e):
        query = search_input.current.value if search_input.current else ""
        if query:
            query_chars = set(query)
            for k_list in kanji_by_grade.values():
                for k in k_list:
                    if k in query_chars:
                        known_kanji.add(k)
        else:
            known_kanji.update(kanji_by_grade.get(active_grade[0], []))

        save_known_kanji(known_kanji)
        build_grid(search_query=query)

    def deselect_all_grade(e):
        query = search_input.current.value if search_input.current else ""
        if query:
            query_chars = set(query)
            for k_list in kanji_by_grade.values():
                for k in k_list:
                    if k in query_chars:
                        known_kanji.discard(k)
        else:
            known_kanji.difference_update(kanji_by_grade.get(active_grade[0], []))

        save_known_kanji(known_kanji)
        build_grid(search_query=query)

    def nav_to_grade(g):
        if search_input.current:
            search_input.current.value = ""
        build_grid(grade=g)

    grade_nav_controls: list[ft.Control] = []
    for g in GRADE_ORDER:
        if g not in kanji_by_grade:
            continue
        btn = ft.TextButton(
            content=ft.Text(GRADE_LABELS.get(g, g)),
            style=ft.ButtonStyle(
                color=MUTED,
                bgcolor={ft.ControlState.DEFAULT: ft.Colors.TRANSPARENT}
            ),
            on_click=lambda e, grade=g: nav_to_grade(grade),
        )
        grade_nav_btns[g] = btn
        grade_nav_controls.append(btn)

    grade_nav = ft.Container(
        content=ft.Column(controls=grade_nav_controls, spacing=2),
        width=120,
        padding=ft.Padding(left=0, top=0, right=16, bottom=0),
        border=ft.Border.only(right=ft.BorderSide(1, BORDER)),
    )

    search_field = ft.TextField(
        ref=search_input,
        hint_text="Paste kanji or phrases...",
        prefix_icon=ft.Icons.SEARCH,
        dense=True,
        text_size=13,
        bgcolor=SURFACE,
        border_color=BORDER,
        focused_border_color=ACCENT,
        border_radius=8,
        on_change=lambda e: build_grid(search_query=e.control.value),
    )

    picker_view = ft.Row([
        grade_nav,
        ft.Column([
            ft.Row([
                ft.Row([
                    menu_btn_picker,
                    ft.Text(ref=picker_title, value="", size=20, weight=ft.FontWeight.W_700, color=TEXT),
                ], spacing=8),
                ft.Container(content=search_field, expand=True, padding=ft.Padding(left=16, top=0, right=16, bottom=0)),
                ft.Text(ref=grade_count_lbl, value="", size=12, color=MUTED),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ft.Row([
                ft.TextButton(content=ft.Text("Select all"), style=ft.ButtonStyle(color=ACCENT),
                              on_click=select_all_grade),
                ft.TextButton(content=ft.Text("Deselect all"), style=ft.ButtonStyle(color=MUTED),
                              on_click=deselect_all_grade),
                ft.Container(expand=True),
                ft.Text(ref=total_lbl, value="", size=12, color=GREEN),
            ]),
            ft.Column(ref=grid_col, controls=[], scroll=ft.ScrollMode.AUTO, expand=True),
        ], expand=True, spacing=8),
    ], expand=True, spacing=16)

    # SHELL / NAV
    content_area = ft.Container(expand=True, padding=24)

    nav_practice = ft.TextButton(
        content=ft.Row([ft.Icon(ft.Icons.EDIT_NOTE_ROUNDED, size=18), ft.Text("Practice", size=14)], spacing=6,
                       tight=True),
        style=ft.ButtonStyle(color=ACCENT),
        on_click=lambda e: show_tab(0),
    )
    nav_picker = ft.TextButton(
        content=ft.Row([ft.Icon(ft.Icons.GRID_VIEW_ROUNDED, size=18), ft.Text("Kanji", size=14)], spacing=6,
                       tight=True),
        style=ft.ButtonStyle(color=MUTED),
        on_click=lambda e: show_tab(1),
    )

    def show_tab(tab):
        current_tab[0] = tab
        if tab == 0:
            content_area.content = practice_view
            nav_practice.style = ft.ButtonStyle(color=ACCENT)
            nav_picker.style = ft.ButtonStyle(color=MUTED)
            refresh_sentences()
        else:
            content_area.content = picker_view
            nav_practice.style = ft.ButtonStyle(color=MUTED)
            nav_picker.style = ft.ButtonStyle(color=ACCENT)
            build_grid(active_grade[0])
        page.update()

    def on_keyboard(e: ft.KeyboardEvent):
        if e.key == " " and focus_mode[0] and current_tab[0] == 0:
            refresh_sentences()
            return
        if e.ctrl:
            step = 0.1
            if e.key == "+" or e.key == "=":
                font_scale[0] = min(2.5, round(font_scale[0] + step, 2))
                rebuild_cards()
                page.update()
            elif e.key == "-":
                font_scale[0] = max(0.5, round(font_scale[0] - step, 2))
                rebuild_cards()
                page.update()
        elif e.key == "F11":
            page.window.full_screen = not page.window.full_screen
            page.update()

    page.on_keyboard_event = on_keyboard

    page.add(
        ft.Row([
            ft.Container(
                ref=sidebar,
                visible=True,
                content=ft.Column([
                    ft.Container(
                        content=ft.Column([
                            ft.Text("書き", size=28, weight=ft.FontWeight.W_700, color=ACCENT, font_family="NotoJP"),
                            ft.Text("writing practice", size=11, color=MUTED, style=ft.TextStyle(letter_spacing=1.5)),
                        ], spacing=0),
                        padding=ft.Padding(left=0, top=4, right=0, bottom=32),
                    ),
                    nav_practice,
                    nav_picker,
                    ft.Container(expand=True),
                    ft.Text(f"{len(SENTENCES)} sentences", size=11, color=MUTED),
                ], spacing=4),
                bgcolor=SURFACE,
                border=ft.Border.only(right=ft.BorderSide(1, BORDER)),
                padding=ft.Padding(left=20, top=24, right=20, bottom=24),
                width=170,
            ),
            content_area
        ], expand=True, spacing=0)
    )

    content_area.content = practice_view
    refresh_sentences()


ft.run(main)