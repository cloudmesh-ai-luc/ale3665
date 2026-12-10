"""Content-aware PowerPoint layouts for the already-approved outline.

No LLM calls, source edits, external images or unverified educational claims.
"""
from __future__ import annotations

from datetime import date
from io import BytesIO
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

NAVY = RGBColor(18, 37, 65)
BLUE = RGBColor(39, 104, 177)
TEAL = RGBColor(17, 135, 130)
INK = RGBColor(31, 46, 65)
MUTED = RGBColor(94, 111, 132)
WHITE = RGBColor(255, 255, 255)
PALE = RGBColor(245, 248, 252)
BORDER = RGBColor(219, 228, 237)


def rect(slide, x, y, w, h, fill, radius=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    if radius:
        try:
            shape.adjustments[0] = .12
        except (IndexError, AttributeError):
            pass
    return shape


def textbox(slide, text, x, y, w, h, size=20, bold=False, color=INK,
            align=PP_ALIGN.LEFT, margin=.06, valign=MSO_ANCHOR.MIDDLE):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    paragraph = tf.paragraphs[0]
    paragraph.alignment = align
    paragraph.text = str(text)
    paragraph.font.name = 'Aptos'
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color
    return shape


def categorize(title: str, bullets: list[str]) -> str:
    value = title.lower()
    if re.search(r'(precision|recall|\d+\s*%|calculation|worked example)', value) or any(re.search(r'(\d+\s*/\s*\d+|\d+\s*%)', t) for t in bullets):
        return 'example'
    if re.search(r'(versus|vs\.?|comparison|differences|types of|approaches)', value):
        return 'comparison'
    if re.search(r'(workflow|process|training|validation|testing|steps|pipeline)', value):
        return 'workflow'
    return 'concept'


def render_title(prs, topic: str, level: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rect(slide, 0, 0, 13.333, 7.5, NAVY)
    rect(slide, .8, 1.08, 1.3, .09, TEAL)
    textbox(slide, 'LECTURE PRESENTATION', .8, 1.35, 11.5, .5, 14, True, RGBColor(135, 208, 203))
    sz = 35 if len(topic) < 70 else 29
    textbox(slide, topic, .8, 2.0, 11.7, 2.1, sz, True, WHITE)
    textbox(slide, f'Audience: {level.title()}    •    {date.today().isoformat()}',
            .8, 5.45, 11.5, .55, 17, False, RGBColor(206, 220, 234))
    textbox(slide, 'Source-aware lecture • Instructor-reviewed outline',
            .8, 6.22, 11.5, .4, 12, False, RGBColor(161, 181, 200))


def content_header(slide, title: str, number: int, total: int, label: str):
    rect(slide, 0, 0, 13.333, 7.5, WHITE)
    rect(slide, 0, 0, 13.333, .11, TEAL)
    textbox(slide, label.upper().replace('_', ' '), .62, .37, 9, .30, 11, True, BLUE)
    sz = 27 if len(title) < 64 else 23
    textbox(slide, title, .62, .86, 12.0, .97, sz, True, NAVY)
    rect(slide, .64, 1.91, 12.0, .018, BORDER)
    textbox(slide, f'{number} / {total}', 11.6, 6.75, 1, .22, 10, False, MUTED, PP_ALIGN.RIGHT)
    # Footer y=7.15 intentionally reserved for the existing source-attribution layer.


def render_content(prs, data: dict, number: int, total: int):
    title = str(data['title'])
    bullets = [str(item).strip() for item in data['bullets'] if str(item).strip()]
    if not bullets:
        raise ValueError(f'No approved points for slide: {title}')
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    kind = categorize(title, bullets)
    content_header(slide, title, number, total, kind)

    if len(bullets) == 1:
        # A one-point slide is visually deliberate. Never fabricate additional bullets.
        rect(slide, .7, 2.32, 11.95, 3.46, PALE, True)
        rect(slide, .7, 2.32, .11, 3.46, TEAL)
        textbox(slide, 'KEY IDEA' if kind != 'example' else 'WORKED EXAMPLE',
                1.12, 2.62, 10.8, .34, 12, True, BLUE)
        text = bullets[0]
        font = 25 if len(text) < 155 else 21 if len(text) < 270 else 17
        textbox(slide, text, 1.11, 3.11, 10.93, 2.28, font, False, INK,
                valign=MSO_ANCHOR.TOP)
    elif kind == 'workflow' and len(bullets) <= 4:
        h = min(1.0, 3.9 / len(bullets))
        spacing = .18
        start = 2.15
        for i, point in enumerate(bullets):
            y = start + i * (h + spacing)
            rect(slide, .74, y, 11.83, h, PALE, True)
            rect(slide, 1.01, y+.15, .55, .55, TEAL, True)
            textbox(slide, str(i+1), 1.1, y+.18, .36, .45, 15, True, WHITE, PP_ALIGN.CENTER)
            textbox(slide, point, 1.83, y+.07, 10.2, h-.11,
                    18 if len(point) < 190 else 15, False, INK)
    else:
        # One large card per point; two columns when 3 or 4 points.
        n = len(bullets)
        cols = 2 if n > 2 else 1
        rows = (n+cols-1)//cols
        left, top, gap_x, gap_y = .7, 2.24, .20, .25
        usable_w, usable_h = 11.94, 3.92
        w = (usable_w-gap_x*(cols-1))/cols
        h = (usable_h-gap_y*(rows-1))/rows
        for i, point in enumerate(bullets):
            x = left + (i%cols)*(w+gap_x)
            y = top + (i//cols)*(h+gap_y)
            rect(slide, x, y, w, h, PALE, True)
            rect(slide, x+.22, y+.27, .07, h-.54, TEAL)
            density = len(point)/max(w, 1)
            font = 22 if density < 19 else 19 if density < 30 else 16 if density < 42 else 14
            textbox(slide, point, x+.44, y+.17, w-.72, h-.34, font,
                    False, INK, valign=MSO_ANCHOR.MIDDLE)


def generate_presentation_v08(topic: str, skill_level: str = 'beginner',
                              slide_count: int = 5, content: dict | None = None) -> BytesIO:
    if not isinstance(content, dict):
        raise ValueError('Approved lecture content is required.')
    data = content.get('slides')
    if not isinstance(data, list) or len(data) != slide_count:
        raise ValueError('The generated slide count is incorrect.')
    if not data or not all(isinstance(x, dict) for x in data):
        raise ValueError('Invalid lecture slide data.')
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    render_title(prs, topic, skill_level)
    for number, item in enumerate(data[1:], start=2):
        if not isinstance(item.get('bullets'), list) or not item.get('title'):
            raise ValueError('Invalid approved content slide.')
        render_content(prs, item, number, slide_count)
    output = BytesIO()
    prs.save(output)
    output.seek(0)
    return output
