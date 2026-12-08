"""Manim explainer template (3Blue1Brown style), Arabic or English, from a JSON brief.

Render (preview, then final):
  BRIEF=brief.json manim -ql manim_explainer.py Explainer          # 480p quick check
  BRIEF=brief.json manim -qh manim_explainer.py Explainer          # 1080p
  BRIEF=brief.json VERTICAL=1 manim -qh manim_explainer.py Explainer   # 1080x1920 for Reels

Brief keys (all optional):
  title, subtitle, points: [..], chart: {"title":..,"labels":[..],"values":[..]},
  equation (LaTeX, needs a TeX install), outro, accent ("#hex"), font, rtl (true for Arabic)
"""
import json
import os

from manim import (DOWN, LEFT, RIGHT, UP, Circumscribe, Create, FadeIn, GrowFromEdge, Rectangle,
                   FadeOut, GrowFromCenter, LaggedStart, MathTex, ReplacementTransform,
                   Scene, Text, VGroup, Write, config, Indicate, Line, Dot, ManimColor)

BRIEF = {
    "title": "كيف تعمل الخطة؟",
    "subtitle": "ثلاث خطوات بسيطة",
    "points": ["اختر المنتج", "صوّر الفيديو", "انشر في وقت الذروة"],
    "chart": {"title": "المبيعات الأسبوعية", "labels": ["1", "2", "3", "4"], "values": [3, 5, 4, 8]},
    "outro": "جرّبها اليوم",
    "accent": "#F5A623",
    "font": "Noto Sans Arabic",
    "rtl": True,
}
path = os.environ.get("BRIEF")
if path and os.path.exists(path):
    BRIEF.update(json.load(open(path, encoding="utf-8")))

if os.environ.get("VERTICAL"):
    config.pixel_width, config.pixel_height = 1080, 1920
    config.frame_width, config.frame_height = 9, 16

ACCENT = ManimColor(BRIEF.get("accent", "#F5A623"))
FONT = BRIEF.get("font", "Noto Sans Arabic")
RTL = bool(BRIEF.get("rtl", True))
W = config.frame_width
SCALE = 1.3 if config.frame_height > config.frame_width else 1.0   # bigger type on 9:16


def T(s, size=40, color=None, weight="NORMAL"):
    t = Text(s, font=FONT, font_size=size * SCALE, weight=weight)
    if color is not None:
        t.set_color(color)
    if t.width > W * 0.88:            # keep long lines inside the frame
        t.scale_to_fit_width(W * 0.88)
    return t


class Explainer(Scene):
    def construct(self):
        # 1. title
        title = T(BRIEF["title"], 64, weight="BOLD")
        sub = T(BRIEF.get("subtitle", ""), 34, color=ACCENT).next_to(title, DOWN, buff=0.4)
        rule = Line(LEFT * 2, RIGHT * 2, color=ACCENT).next_to(sub, DOWN, buff=0.3)
        self.play(Write(title), run_time=1.2)
        self.play(FadeIn(sub, shift=UP * 0.2), Create(rule))
        self.wait(0.6)
        head = VGroup(title, sub, rule)
        small = T(BRIEF["title"], 36, weight="BOLD").to_edge(UP, buff=0.5)
        self.play(ReplacementTransform(head, small))

        # 2. numbered points, revealed one by one, aligned for the reading direction
        pts = BRIEF.get("points", [])
        if pts:
            rows = VGroup()
            for i, p in enumerate(pts, 1):
                num = T(str(i), 34, color=ACCENT, weight="BOLD")
                dot = Dot(color=ACCENT, radius=0.32 * SCALE).set_fill(opacity=0.18)
                badge = VGroup(dot, num.move_to(dot))
                txt = T(p, 34)
                row = VGroup(txt, badge).arrange(RIGHT, buff=0.35) if RTL else VGroup(badge, txt).arrange(RIGHT, buff=0.35)
                rows.add(row)
            rows.arrange(DOWN, buff=0.55 * SCALE, aligned_edge=RIGHT if RTL else LEFT).move_to(DOWN * 0.4)
            if rows.width > W * 0.9:
                rows.scale_to_fit_width(W * 0.9)
            for r in rows:
                self.play(FadeIn(r, shift=(LEFT if RTL else RIGHT) * 0.3), run_time=0.6)
                self.play(Indicate(r[-1] if RTL else r[0], color=ACCENT), run_time=0.4)
            self.wait(0.8)
            self.play(FadeOut(rows))

        # 3. bar chart that grows, then the top bar gets circled
        ch = BRIEF.get("chart")
        if ch and ch.get("values"):
            # hand-built bars: plain Text labels, so no LaTeX install is needed
            vals = ch["values"]
            labels = ch.get("labels") or [str(i + 1) for i in range(len(vals))]
            n, top_v = len(vals), max(vals)
            area_w, area_h = min(W * 0.8, 8), 4.0 * SCALE
            bw = area_w / n * 0.6
            base = Line(LEFT * area_w / 2, RIGHT * area_w / 2, color="#888888")
            bars, names, nums = VGroup(), VGroup(), VGroup()
            for i, (v, lab) in enumerate(zip(vals, labels)):
                x = -area_w / 2 + area_w / n * (i + 0.5)
                h = max(0.05, area_h * v / top_v)
                bar = Rectangle(width=bw, height=h, stroke_width=0).set_fill(ACCENT, 0.9 if v == top_v else 0.55)
                bar.move_to([x, h / 2, 0])
                bars.add(bar)
                names.add(T(str(lab), 24, color="#BBBBBB").move_to([x, -0.35, 0]))
                nums.add(T(str(v), 26, weight="BOLD").move_to([x, h + 0.3, 0]))
            chart = VGroup(base, bars, names, nums)
            ctitle = T(ch.get("title", ""), 30)
            block = VGroup(ctitle, chart).arrange(DOWN, buff=0.6).move_to(DOWN * 0.4)
            self.play(FadeIn(ctitle), Create(base), FadeIn(names))
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.2), run_time=1.6)
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in nums], lag_ratio=0.15))
            self.play(Circumscribe(bars[vals.index(top_v)], color=ACCENT))
            self.wait(0.6)
            self.play(FadeOut(block))

        # 4. optional equation (needs LaTeX installed)
        eq = BRIEF.get("equation")
        if eq:
            m = MathTex(eq, font_size=72).set_color_by_gradient(ACCENT, "#FFFFFF")
            self.play(Write(m))
            self.wait(1)
            self.play(FadeOut(m))

        # 5. outro
        out = T(BRIEF.get("outro", ""), 60, color=ACCENT, weight="BOLD")
        self.play(ReplacementTransform(small, out))
        self.play(GrowFromCenter(Line(LEFT * 1.5, RIGHT * 1.5, color=ACCENT).next_to(out, DOWN, buff=0.3)))
        self.wait(1.2)
