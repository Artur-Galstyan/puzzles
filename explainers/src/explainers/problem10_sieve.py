"""Project Euler Problem 10: Visual-first Sieve of Eratosthenes explainer."""

from __future__ import annotations

import math

try:
    from manim import *  # noqa: F403
except ImportError:
    Scene = object


BG_COLOR = "#0B101B"
CELL_FILL = "#162233"
CELL_STROKE = "#4A6FA5"
PRIME_FILL = "#1E6F43"
PRIME_STROKE = "#4ADE80"
GOLD = "#FACC15"
RED = "#EF4444"
CROSSED_FILL = "#181B22"
CROSSED_STROKE = "#374151"
CROSSED_TEXT = "#525B6B"
CYAN = "#38BDF8"
TEXT_LIGHT = "#F1F5F9"
CUE_TEXT = "#E2E8F0"
TEXT_MUTED = "#94A3B8"
PANEL_FILL = "#0F172A"
PANEL_STROKE = "#273449"

HEADER_Y = 3.35
CUE_Y = -3.25


def sieve_basic(limit: int) -> int:
    """Return the sum of all primes strictly below ``limit``."""
    if limit <= 2:
        return 0
    is_prime = bytearray(b"\x01") * limit
    is_prime[0] = is_prime[1] = 0
    for n in range(4, limit, 2):
        is_prime[n] = 0
    for p in range(3, math.isqrt(limit - 1) + 1, 2):
        if is_prime[p]:
            step = 2 * p
            start = p * p
            is_prime[start:limit:step] = bytes(len(range(start, limit, step)))
    return sum(i for i, flag in enumerate(is_prime) if flag)


def sieve_odd(limit: int) -> int:
    """Return the sum of all primes strictly below ``limit`` using an odd-only sieve."""
    if limit <= 2:
        return 0
    sievebound = (limit - 1) // 2
    if 2 * sievebound + 1 >= limit:
        sievebound -= 1
    crosslimit = (math.isqrt(limit - 1) - 1) // 2
    sieve = bytearray(sievebound + 1)
    for i in range(1, crosslimit + 1):
        if not sieve[i]:
            step = 2 * i + 1
            start = 2 * i * (i + 1)
            count = (sievebound - start) // step + 1
            if count > 0:
                sieve[start : sievebound + 1 : step] = b"\x01" * count
    return 2 + sum(2 * i + 1 for i in range(1, sievebound + 1) if not sieve[i])


class SieveOfEratosthenes(Scene):
    """5-act visual-first explainer for Project Euler Problem 10."""

    def construct(self) -> None:
        self.camera.background_color = BG_COLOR
        self._cue: Mobject | None = None
        self._act1_goal()
        self._act2_trial_division()
        self._act3_classical_sieve()
        self._act4_odd_only_sieve()
        self._act5_finale()

    # ------------------------------------------------------------------
    # Shared visual helpers
    # ------------------------------------------------------------------
    def _tile(
        self,
        text: str,
        size: float = 0.68,
        fill: str = CELL_FILL,
        stroke: str = CELL_STROKE,
        text_color: str = TEXT_LIGHT,
        font_size: int = 23,
        stroke_width: float = 2.0,
    ) -> VGroup:
        box = RoundedRectangle(
            width=size,
            height=size,
            corner_radius=size * 0.14,
            fill_color=fill,
            fill_opacity=1.0,
            stroke_color=stroke,
            stroke_width=stroke_width,
        )
        lbl = Text(text, font_size=font_size, weight=BOLD, color=text_color)
        lbl.move_to(box)
        return VGroup(box, lbl)

    def _pill(
        self,
        content: Mobject,
        fill: str = PANEL_FILL,
        stroke: str = PANEL_STROKE,
        buff: float = 0.14,
        stroke_width: float = 1.8,
        corner_radius: float = 0.12,
    ) -> VGroup:
        bg = SurroundingRectangle(
            content,
            buff=buff,
            corner_radius=corner_radius,
            fill_color=fill,
            fill_opacity=0.96,
            stroke_color=stroke,
            stroke_width=stroke_width,
        )
        return VGroup(bg, content)

    def _header(self, label: str) -> Text:
        hdr = Text(label, font_size=32, weight=BOLD, color=TEXT_LIGHT)
        hdr.to_edge(LEFT, buff=0.55)
        hdr.set_y(HEADER_Y)
        return hdr

    def _set_cue(
        self, text: str, color: str = CUE_TEXT, run_time: float = 0.28
    ) -> None:
        new_cue = Text(text, font_size=26, color=color)
        if new_cue.width > 12.2:
            new_cue.scale_to_fit_width(12.2)
        new_cue.move_to([0.0, CUE_Y, 0.0])

        if self._cue is None:
            self.play(FadeIn(new_cue, shift=UP * 0.08), run_time=run_time)
        else:
            old_cue = self._cue
            self.play(
                AnimationGroup(
                    FadeOut(old_cue, shift=DOWN * 0.06, run_time=0.13),
                    FadeIn(new_cue, shift=UP * 0.06, run_time=0.18),
                    lag_ratio=0.65,
                )
            )
        self._cue = new_cue

    def _slash(self, tile: VGroup, color: str = RED, stroke_width: float = 2.8) -> Line:
        box = tile[0]
        inset = box.width * 0.18
        p1 = box.get_corner(DL) + RIGHT * inset + UP * inset
        p2 = box.get_corner(UR) + LEFT * inset + DOWN * inset
        return Line(p1, p2, color=color, stroke_width=stroke_width)

    def _ring(
        self,
        tile: VGroup,
        color: str = GOLD,
        stroke_width: float = 3.0,
        z_index: float = 8,
    ) -> RoundedRectangle:
        box = tile[0]
        ring = RoundedRectangle(
            width=box.width + 0.05,
            height=box.height + 0.05,
            corner_radius=box.width * 0.16,
            fill_opacity=0.0,
            stroke_color=color,
            stroke_width=stroke_width,
        )
        ring.move_to(box)
        ring.set_z_index(z_index)
        return ring

    def _to_prime(self, tile: VGroup) -> Animation:
        return AnimationGroup(
            tile[0]
            .animate.set_fill(PRIME_FILL, opacity=1.0)
            .set_stroke(PRIME_STROKE, width=2.4),
            tile[1].animate.set_color(TEXT_LIGHT),
        )

    def _to_crossed_hit(self, tile: VGroup, slash: Line) -> Animation:
        return AnimationGroup(
            tile[0].animate.set_fill("#3B1519", opacity=1.0).set_stroke(RED, width=2.4),
            tile[1].animate.set_color("#FCA5A5"),
            Create(slash),
        )

    def _to_crossed_dim(self, tile: VGroup, slash: Line) -> Animation:
        return AnimationGroup(
            tile[0]
            .animate.set_fill(CROSSED_FILL, opacity=1.0)
            .set_stroke(CROSSED_STROKE, width=1.6),
            tile[1].animate.set_color(CROSSED_TEXT),
            slash.animate.set_stroke(CROSSED_STROKE, width=2.2, opacity=0.8),
        )

    def _clear(self, *keep: Mobject, run_time: float = 0.32) -> None:
        keep_ids = {id(m) for m in keep}
        targets = [m for m in list(self.mobjects) if id(m) not in keep_ids]
        if targets:
            self.play(*[FadeOut(m) for m in targets], run_time=run_time)
        if self._cue is not None and id(self._cue) not in keep_ids:
            self._cue = None

    # ------------------------------------------------------------------
    # Act 1: Goal (~6s)
    # ------------------------------------------------------------------
    def _act1_goal(self) -> None:
        badge = self._pill(
            Text("Project Euler #10", font_size=20, weight=BOLD, color=TEXT_MUTED),
            fill=PANEL_FILL,
            stroke=PANEL_STROKE,
            buff=0.12,
        )
        badge.to_edge(LEFT, buff=0.55)
        badge.set_y(HEADER_Y)

        primes = [2, 3, 5, 7, 11, 13]
        row_items: list[Mobject] = []
        for idx, p in enumerate(primes):
            row_items.append(
                self._tile(
                    str(p),
                    size=0.86,
                    fill=PRIME_FILL,
                    stroke=PRIME_STROKE,
                    font_size=28,
                    stroke_width=2.4,
                )
            )
            if idx < len(primes) - 1:
                row_items.append(MathTex("+", font_size=36, color=TEXT_MUTED))
        row_items.append(MathTex("+", font_size=36, color=TEXT_MUTED))
        row_items.append(MathTex(r"\cdots", font_size=40, color=PRIME_STROKE))

        prime_row = VGroup(*row_items).arrange(RIGHT, buff=0.16).move_to(UP * 0.25)
        if prime_row.width > 12.0:
            prime_row.scale_to_fit_width(12.0)

        cue = Text("Goal: sum all primes below N", font_size=26, color=CUE_TEXT)
        cue.move_to([0.0, CUE_Y, 0.0])
        self._cue = cue

        self.play(
            FadeIn(badge, shift=DOWN * 0.08),
            FadeIn(cue, shift=UP * 0.08),
            LaggedStart(
                *[FadeIn(item, scale=0.75) for item in prime_row], lag_ratio=0.08
            ),
            run_time=1.15,
        )
        self.wait(0.75)

        eq = MathTex(r"\sum_{", r"p", r" < N} ", r"p", font_size=82, color=TEXT_LIGHT)
        eq[1].set_color(PRIME_STROKE)
        eq[3].set_color(PRIME_STROKE)
        eq.move_to(UP * 0.60)

        n_tag = MathTex(r"N = 2\,000\,000", font_size=44, color=GOLD)
        n_tag.next_to(eq, DOWN, buff=0.50)

        self.play(ReplacementTransform(prime_row, eq), run_time=0.75)
        self.play(FadeIn(n_tag, shift=UP * 0.12), run_time=0.38)
        self.wait(2.0)
        self._clear(run_time=0.32)

    # ------------------------------------------------------------------
    # Act 2: Trial Division & The Flip (~18s)
    # ------------------------------------------------------------------
    def _act2_trial_division(self) -> None:
        hdr = self._header("1. Trial Division")
        self.play(FadeIn(hdr, shift=DOWN * 0.08), run_time=0.35)

        # Beat 2A: Side-by-side probe demo on 25 (composite) and 29 (prime)
        self._set_cue("Test each candidate n by dividing up to √n")

        t25 = self._tile("25", size=1.18, font_size=38, stroke_width=2.5).move_to(
            LEFT * 3.20 + UP * 1.05
        )
        t29 = self._tile("29", size=1.18, font_size=38, stroke_width=2.5).move_to(
            RIGHT * 3.20 + UP * 1.05
        )

        bound29 = self._pill(
            MathTex(r"d \le \sqrt{29} \approx 5.3", font_size=24, color=CYAN),
            fill=PANEL_FILL,
            stroke=CYAN,
            buff=0.10,
            stroke_width=1.5,
        ).next_to(t29, UP, buff=0.22)

        probes25 = (
            VGroup(
                *[
                    self._pill(
                        MathTex(rf"\div\,{d}", font_size=25, color=TEXT_LIGHT),
                        buff=0.13,
                    )
                    for d in (2, 3, 5)
                ]
            )
            .arrange(RIGHT, buff=0.32)
            .move_to(LEFT * 3.20 + DOWN * 0.55)
        )
        probes29 = (
            VGroup(
                *[
                    self._pill(
                        MathTex(rf"\div\,{d}", font_size=25, color=TEXT_LIGHT),
                        buff=0.13,
                    )
                    for d in (2, 3, 5)
                ]
            )
            .arrange(RIGHT, buff=0.32)
            .move_to(RIGHT * 3.20 + DOWN * 0.55)
        )

        self.play(
            FadeIn(t25, scale=0.85), FadeIn(probes25, shift=UP * 0.12), run_time=0.4
        )

        for idx, hit in [(0, False), (1, False), (2, True)]:
            p_pill = probes25[idx]
            arrow = Arrow(
                p_pill.get_top(),
                t25.get_bottom() + LEFT * (0.26 * (1 - idx)),
                buff=0.07,
                stroke_width=2.8,
                max_tip_length_to_length_ratio=0.22,
                color=GOLD if hit else "#CBD5E1",
            )
            if not hit:
                x_mark = MathTex(r"\times", font_size=32, color=RED).next_to(
                    arrow.get_center(), RIGHT, buff=0.06
                )
                self.play(
                    GrowArrow(arrow),
                    p_pill[0].animate.set_stroke(RED, width=2.0),
                    run_time=0.18,
                )
                self.play(FadeIn(x_mark, scale=1.25), run_time=0.11)
                self.play(
                    FadeOut(arrow),
                    FadeOut(x_mark),
                    p_pill.animate.set_opacity(0.35),
                    run_time=0.15,
                )
            else:
                slash25 = self._slash(t25, color=RED, stroke_width=3.8)
                split_pill = self._pill(
                    MathTex(r"5 \times 5", font_size=28, color=GOLD),
                    fill="#3B1519",
                    stroke=RED,
                    buff=0.12,
                    stroke_width=2.0,
                ).next_to(probes25, DOWN, buff=0.28)
                comp_lbl = Text(
                    "Composite", font_size=22, weight=BOLD, color="#FCA5A5"
                ).next_to(split_pill, DOWN, buff=0.22)
                self.play(
                    GrowArrow(arrow),
                    p_pill[0].animate.set_stroke(GOLD, width=2.4),
                    run_time=0.25,
                )
                self.play(
                    self._to_crossed_hit(t25, slash25),
                    FadeIn(split_pill, scale=0.82),
                    run_time=0.38,
                )
                self.play(
                    FadeOut(arrow),
                    self._to_crossed_dim(t25, slash25),
                    FadeIn(comp_lbl, shift=UP * 0.08),
                    run_time=0.28,
                )

        self.play(
            FadeIn(t29, scale=0.85),
            FadeIn(bound29, shift=DOWN * 0.08),
            FadeIn(probes29, shift=UP * 0.12),
            run_time=0.4,
        )
        for idx in (0, 1, 2):
            p_pill = probes29[idx]
            arrow = Arrow(
                p_pill.get_top(),
                t29.get_bottom() + LEFT * (0.26 * (1 - idx)),
                buff=0.07,
                stroke_width=2.8,
                max_tip_length_to_length_ratio=0.22,
                color="#CBD5E1",
            )
            x_mark = MathTex(r"\times", font_size=32, color=RED).next_to(
                arrow.get_center(), RIGHT, buff=0.06
            )
            self.play(
                GrowArrow(arrow),
                p_pill[0].animate.set_stroke(RED, width=2.0),
                run_time=0.17,
            )
            self.play(FadeIn(x_mark, scale=1.25), run_time=0.10)
            self.play(
                FadeOut(arrow),
                FadeOut(x_mark),
                p_pill.animate.set_opacity(0.35),
                run_time=0.13,
            )

        ring29 = self._ring(t29, color=PRIME_STROKE, stroke_width=3.8)
        prime_lbl = Text("Prime", font_size=22, weight=BOLD, color=PRIME_STROKE)
        prime_lbl.move_to([3.20, -1.42, 0.0])
        self.play(
            self._to_prime(t29),
            Create(ring29),
            FadeIn(prime_lbl, shift=UP * 0.08),
            run_time=0.42,
        )
        self.play(FadeOut(ring29), run_time=0.22)
        self.wait(1.8)
        self._clear(hdr, self._cue, run_time=0.35)

        # Beat 2B: Cost explosion bars
        self._set_cue("Testing millions of numbers takes too many divisions")

        bar_x0 = -2.60
        y1, y2 = 0.72, -0.62
        axis = Line(
            [bar_x0, -1.25, 0.0],
            [bar_x0, 1.35, 0.0],
            color=PANEL_STROKE,
            stroke_width=2.4,
        )

        lbl1 = Text("N = 1,000,000", font_size=26, weight=BOLD, color=TEXT_LIGHT)
        lbl1.move_to([0.0, y1, 0.0]).align_to(RIGHT * (bar_x0 - 0.30), RIGHT)
        lbl2 = Text("N = 5,000,000", font_size=26, weight=BOLD, color=TEXT_LIGHT)
        lbl2.move_to([0.0, y2, 0.0]).align_to(RIGHT * (bar_x0 - 0.30), RIGHT)

        bar1_start = Rectangle(
            width=0.04,
            height=0.58,
            fill_color="#F97316",
            fill_opacity=0.95,
            stroke_width=0,
        ).move_to([bar_x0 + 0.02, y1, 0.0])
        bar1_end = (
            RoundedRectangle(
                width=1.25,
                height=0.58,
                corner_radius=0.08,
                fill_color="#F97316",
                fill_opacity=0.95,
                stroke_color="#FB923C",
                stroke_width=1.6,
            )
            .align_to(bar1_start, LEFT)
            .set_y(y1)
        )
        val1 = Text(
            "> 20M divisions", font_size=25, weight=BOLD, color="#FB923C"
        ).next_to(bar1_end, RIGHT, buff=0.25)

        bar2_start = Rectangle(
            width=0.04, height=0.58, fill_color=RED, fill_opacity=0.95, stroke_width=0
        ).move_to([bar_x0 + 0.02, y2, 0.0])
        bar2_end = (
            RoundedRectangle(
                width=5.30,
                height=0.58,
                corner_radius=0.08,
                fill_color=RED,
                fill_opacity=0.95,
                stroke_color="#FCA5A5",
                stroke_width=1.6,
            )
            .align_to(bar2_start, LEFT)
            .set_y(y2)
        )
        val2 = Text("> 200M divisions", font_size=25, weight=BOLD, color=RED).next_to(
            bar2_end, RIGHT, buff=0.25
        )
        if val2.get_right()[0] > 6.45:
            val2.scale_to_fit_width(6.45 - val2.get_left()[0]).next_to(
                bar2_end, RIGHT, buff=0.22
            )

        self.play(FadeIn(axis), FadeIn(lbl1), FadeIn(lbl2), run_time=0.35)
        self.add(bar1_start)
        self.play(
            Transform(bar1_start, bar1_end),
            FadeIn(val1, shift=RIGHT * 0.12),
            run_time=0.65,
        )
        self.add(bar2_start)
        self.play(
            Transform(bar2_start, bar2_end),
            FadeIn(val2, shift=RIGHT * 0.16),
            run_time=0.85,
        )
        self.wait(2.0)
        self._clear(hdr, self._cue, run_time=0.35)

        # Beat 2C: The Flip
        self._set_cue("Flip it: cross out multiples of each prime instead")

        node_n = VGroup(
            Circle(
                radius=0.45,
                fill_color=CELL_FILL,
                fill_opacity=1.0,
                stroke_color=TEXT_LIGHT,
                stroke_width=2.8,
            ),
            MathTex("n", font_size=36, color=TEXT_LIGHT),
        ).move_to(LEFT * 2.45 + UP * 0.25)

        row_ys = [1.45, 0.65, -0.15, -0.95]
        div_nodes = VGroup()
        in_arrows = VGroup()
        q_marks = VGroup()
        for d, y in zip((2, 3, 5, 7), row_ys):
            dn = VGroup(
                Circle(
                    radius=0.28,
                    fill_color=PANEL_FILL,
                    fill_opacity=1.0,
                    stroke_color=CELL_STROKE,
                    stroke_width=2.0,
                ),
                MathTex(str(d), font_size=25, color=TEXT_MUTED),
            ).move_to(LEFT * 5.20 + UP * y)
            arr = Arrow(
                dn.get_right(),
                node_n.get_left() + UP * ((y - 0.25) * 0.22),
                buff=0.08,
                stroke_width=2.4,
                max_tip_length_to_length_ratio=0.14,
                color=RED,
            )
            qm = Text("?", font_size=18, weight=BOLD, color=RED).move_to(
                arr.get_center() + UP * 0.22
            )
            div_nodes.add(dn)
            in_arrows.add(arr)
            q_marks.add(qm)

        left_lbl = Text(
            "Test divisors of n", font_size=23, weight=BOLD, color="#FCA5A5"
        ).move_to(LEFT * 3.85 + DOWN * 1.95)

        flip_arrow = Arrow(
            LEFT * 1.15 + UP * 0.25,
            RIGHT * 1.15 + UP * 0.25,
            buff=0.0,
            color=GOLD,
            stroke_width=6.5,
            max_tip_length_to_length_ratio=0.24,
        )

        node_p = VGroup(
            Circle(
                radius=0.45,
                fill_color="#3B2F0B",
                fill_opacity=1.0,
                stroke_color=GOLD,
                stroke_width=3.2,
            ),
            MathTex("p", font_size=36, color=GOLD),
        ).move_to(RIGHT * 2.45 + UP * 0.25)

        mult_nodes = VGroup()
        out_arrows = VGroup()
        mult_slashes = VGroup()
        for k, y in zip((2, 3, 4, 5), row_ys):
            mn = VGroup(
                Circle(
                    radius=0.32,
                    fill_color=CELL_FILL,
                    fill_opacity=1.0,
                    stroke_color=CELL_STROKE,
                    stroke_width=2.0,
                ),
                MathTex(f"{k}p", font_size=23, color=TEXT_LIGHT),
            ).move_to(RIGHT * 5.20 + UP * y)
            arr = Arrow(
                node_p.get_right() + UP * ((y - 0.25) * 0.22),
                mn.get_left(),
                buff=0.08,
                stroke_width=2.6,
                max_tip_length_to_length_ratio=0.14,
                color=RED,
            )
            r = 0.23
            sl = Line(
                mn.get_center() + DL * r,
                mn.get_center() + UR * r,
                color=RED,
                stroke_width=3.0,
            )
            mult_nodes.add(mn)
            out_arrows.add(arr)
            mult_slashes.add(sl)

        right_lbl = Text(
            "Mark multiples of p", font_size=23, weight=BOLD, color=GOLD
        ).move_to(RIGHT * 3.85 + DOWN * 1.95)

        self.play(
            FadeIn(node_n),
            FadeIn(div_nodes),
            LaggedStart(*[GrowArrow(a) for a in in_arrows], lag_ratio=0.08),
            FadeIn(q_marks),
            FadeIn(left_lbl),
            run_time=0.8,
        )
        self.wait(0.35)
        self.play(
            GrowArrow(flip_arrow),
            FadeIn(node_p, scale=0.82),
            FadeIn(mult_nodes),
            run_time=0.6,
        )
        self.play(
            LaggedStart(
                *[
                    AnimationGroup(
                        GrowArrow(arr),
                        mn[0]
                        .animate.set_fill(CROSSED_FILL, opacity=1.0)
                        .set_stroke(RED, width=2.2),
                        mn[1].animate.set_color(CROSSED_TEXT),
                        Create(sl),
                    )
                    for arr, mn, sl in zip(out_arrows, mult_nodes, mult_slashes)
                ],
                lag_ratio=0.12,
            ),
            FadeIn(right_lbl, shift=UP * 0.08),
            run_time=0.95,
        )
        self.wait(2.4)
        self._clear(run_time=0.4)

    # ------------------------------------------------------------------
    # Act 3: Classical Sieve on 6x6 Grid (N = 36, sqrt(36) = 6) (~28s)
    # ------------------------------------------------------------------
    def _act3_classical_sieve(self) -> None:
        hdr = self._header("2. Sieve of Eratosthenes")
        n_badge = self._pill(
            MathTex(r"N = 36,\;\; \sqrt{36} = 6", font_size=25, color=CYAN),
            fill=PANEL_FILL,
            stroke=CYAN,
            buff=0.12,
            stroke_width=1.5,
        )
        n_badge.to_edge(RIGHT, buff=0.55)
        n_badge.set_y(HEADER_Y)

        # 6x6 grid centered at (-2.25, 0.25) -> y in [-1.99, +2.49], x in [-4.49, -0.01]
        tile_sz = 0.68
        gap = 0.08
        pitch = tile_sz + gap
        origin_x = -2.25 - 2.5 * pitch
        origin_y = 0.25 + 2.5 * pitch

        tiles: dict[int, VGroup] = {}
        slashes: dict[int, Line] = {}
        for n in range(1, 37):
            row, col = divmod(n - 1, 6)
            t = self._tile(str(n), size=tile_sz, font_size=22)
            t.move_to([origin_x + col * pitch, origin_y - row * pitch, 0.0])
            tiles[n] = t

        panel_x = 3.70

        def swatch(fill: str, stroke: str, label: str, slashed: bool = False) -> VGroup:
            sq = RoundedRectangle(
                width=0.26,
                height=0.26,
                corner_radius=0.05,
                fill_color=fill,
                fill_opacity=1.0,
                stroke_color=stroke,
                stroke_width=1.8,
            )
            icon = VGroup(sq)
            if slashed:
                icon.add(
                    Line(
                        sq.get_corner(DL) + UR * 0.05,
                        sq.get_corner(UR) + DL * 0.05,
                        color=CROSSED_STROKE,
                        stroke_width=2.0,
                    )
                )
            txt = Text(
                label,
                font_size=18,
                color=GOLD if label == "Active p" else TEXT_MUTED,
            ).next_to(sq, RIGHT, buff=0.09)
            return VGroup(icon, txt)

        legend = (
            VGroup(
                swatch(PRIME_FILL, PRIME_STROKE, "Prime"),
                swatch("#3B2F0B", GOLD, "Active p"),
                swatch(CROSSED_FILL, CROSSED_STROKE, "Crossed", slashed=True),
            )
            .arrange(RIGHT, buff=0.28)
            .move_to([panel_x, 2.05, 0.0])
        )
        if legend.get_right()[0] > 6.45:
            legend.scale_to_fit_width(4.8).move_to([panel_x, 2.05, 0.0])

        card_bg = RoundedRectangle(
            width=4.55,
            height=2.40,
            corner_radius=0.16,
            fill_color=PANEL_FILL,
            fill_opacity=0.96,
            stroke_color=PANEL_STROKE,
            stroke_width=2.0,
        ).move_to([panel_x, 0.25, 0.0])

        status_mobj: Mobject | None = None

        def set_status(
            p_tex: str,
            start_tex: str | None = None,
            step_tex: str | None = None,
            step_color: str = RED,
        ) -> None:
            nonlocal status_mobj
            lines: list[Mobject] = [MathTex(p_tex, font_size=38, color=GOLD)]
            if start_tex is not None:
                lines.append(MathTex(start_tex, font_size=27, color=TEXT_LIGHT))
            if step_tex is not None:
                lines.append(MathTex(step_tex, font_size=27, color=step_color))
            new_s = VGroup(*lines).arrange(DOWN, buff=0.24).move_to(card_bg)
            if status_mobj is None:
                self.play(FadeIn(new_s, shift=UP * 0.06), run_time=0.26)
            else:
                self.play(
                    AnimationGroup(
                        FadeOut(status_mobj, run_time=0.12),
                        FadeIn(new_s, shift=UP * 0.06, run_time=0.20),
                        lag_ratio=0.65,
                    )
                )
            status_mobj = new_s

        self.play(
            FadeIn(hdr, shift=DOWN * 0.08),
            FadeIn(n_badge, shift=DOWN * 0.08),
            LaggedStart(
                *[FadeIn(tiles[n], scale=0.85) for n in range(1, 37)], lag_ratio=0.01
            ),
            FadeIn(legend),
            FadeIn(card_bg),
            run_time=0.8,
        )

        # Beat 3A: 1 is not prime
        self._set_cue("1 is not prime")
        slashes[1] = self._slash(tiles[1], color=CROSSED_STROKE, stroke_width=2.4)
        self.play(self._to_crossed_dim(tiles[1], slashes[1]), run_time=0.3)
        self.wait(0.8)

        # Beat 3B: p = 2
        self._set_cue("p = 2: cross out all even multiples")
        ring2 = self._ring(tiles[2], color=GOLD)
        self.play(Create(ring2), run_time=0.22)
        set_status(r"p = 2", r"\text{start} = 2^2 = 4", r"\text{step} = +2")
        self.play(FadeOut(ring2), self._to_prime(tiles[2]), run_time=0.25)

        evens = list(range(4, 37, 2))
        for m in evens:
            slashes[m] = self._slash(tiles[m], color=RED, stroke_width=2.6)
        self.play(
            LaggedStart(
                *[self._to_crossed_hit(tiles[m], slashes[m]) for m in evens],
                lag_ratio=0.045,
            ),
            run_time=1.15,
        )
        self.play(
            *[self._to_crossed_dim(tiles[m], slashes[m]) for m in evens],
            run_time=0.3,
        )
        self.wait(1.6)

        # Beat 3C: p = 3
        ring3 = self._ring(tiles[3], color=GOLD)
        self.play(Create(ring3), run_time=0.22)
        set_status(r"p = 3")

        ring6 = self._ring(tiles[6], color=CYAN, stroke_width=2.8)
        tag6 = self._pill(
            MathTex(r"2 \times 3", font_size=20, color=CYAN),
            fill=BG_COLOR,
            stroke=CYAN,
            buff=0.07,
            stroke_width=1.4,
        ).next_to(tiles[6], UP, buff=0.14)
        tag6.set_z_index(12)
        self._set_cue("Why start at 3² = 9? Smaller multiples (6) are already crossed")
        self.play(Create(ring6), FadeIn(tag6, scale=0.85), run_time=0.28)
        self.wait(1.9)
        self.play(FadeOut(ring6), FadeOut(tag6), run_time=0.2)

        set_status(r"p = 3", r"\text{start} = 3^2 = 9", r"\text{step} = +2p = +6")
        self._set_cue("Even multiples are gone — step by +2p = +6")

        ring9 = self._ring(tiles[9], color=GOLD)
        tag9 = self._pill(
            MathTex(r"3^2", font_size=20, color=GOLD),
            fill=BG_COLOR,
            stroke=GOLD,
            buff=0.06,
            stroke_width=1.5,
        ).next_to(tiles[9], RIGHT, buff=0.10)
        tag9.set_z_index(12)
        slashes[9] = self._slash(tiles[9], color=RED, stroke_width=2.8)
        self.play(Create(ring9), FadeIn(tag9, scale=0.85), run_time=0.25)
        self.play(self._to_crossed_hit(tiles[9], slashes[9]), run_time=0.26)
        self.play(FadeOut(ring9), FadeOut(tag9), run_time=0.18)

        col3_targets = [15, 21, 27, 33]
        beam_arrows = VGroup()
        step3_tag = self._pill(
            MathTex(r"+6", font_size=20, color=RED),
            fill=BG_COLOR,
            stroke=RED,
            buff=0.07,
            stroke_width=1.5,
        ).next_to(tiles[33], DOWN, buff=0.16)
        step3_tag.set_z_index(12)

        prev = 9
        self.play(FadeIn(step3_tag, shift=UP * 0.06), run_time=0.18)
        for tgt in col3_targets:
            seg = Arrow(
                tiles[prev].get_bottom() + UP * 0.14,
                tiles[tgt].get_top() + DOWN * 0.14,
                buff=0.0,
                stroke_width=4.2,
                tip_length=0.14,
                color=RED,
            )
            seg.set_z_index(10)
            beam_arrows.add(seg)
            slashes[tgt] = self._slash(tiles[tgt], color=RED, stroke_width=2.8)
            self.play(
                GrowArrow(seg),
                self._to_crossed_hit(tiles[tgt], slashes[tgt]),
                run_time=0.26,
            )
            prev = tgt

        self.play(
            FadeOut(beam_arrows),
            FadeOut(step3_tag),
            FadeOut(ring3),
            self._to_prime(tiles[3]),
            *[self._to_crossed_dim(tiles[m], slashes[m]) for m in [9, *col3_targets]],
            run_time=0.35,
        )
        self.wait(1.6)

        # Beat 3D: p = 5
        ring5 = self._ring(tiles[5], color=GOLD)
        self.play(Create(ring5), run_time=0.22)
        set_status(r"p = 5")

        already5 = VGroup(
            *[self._ring(tiles[m], color=CYAN, stroke_width=2.6) for m in (10, 15, 20)]
        )
        self._set_cue("10, 15, 20 are already crossed — start at 5² = 25")
        self.play(FadeIn(already5, scale=1.06), run_time=0.28)
        self.wait(1.6)
        self.play(FadeOut(already5), run_time=0.2)

        set_status(r"p = 5", r"\text{start} = 5^2 = 25", r"\text{step} = +2p = +10")

        ring25 = self._ring(tiles[25], color=GOLD)
        tag25 = self._pill(
            MathTex(r"5^2", font_size=20, color=GOLD),
            fill=BG_COLOR,
            stroke=GOLD,
            buff=0.06,
            stroke_width=1.5,
        ).next_to(tiles[25], LEFT, buff=0.14)
        tag25.set_z_index(12)
        slashes[25] = self._slash(tiles[25], color=RED, stroke_width=2.8)
        self.play(Create(ring25), FadeIn(tag25, scale=0.85), run_time=0.25)
        self.play(self._to_crossed_hit(tiles[25], slashes[25]), run_time=0.26)
        self.play(FadeOut(ring25), FadeOut(tag25), run_time=0.18)

        hop25_35 = CurvedArrow(
            tiles[25].get_bottom() + DOWN * 0.04,
            tiles[35].get_bottom() + DOWN * 0.04,
            angle=0.55,
            color=RED,
            stroke_width=3.4,
            tip_length=0.18,
        )
        hop25_35.set_z_index(10)
        step5_tag = self._pill(
            MathTex(r"+10", font_size=21, color=RED),
            fill=BG_COLOR,
            stroke=RED,
            buff=0.07,
            stroke_width=1.5,
        ).move_to([hop25_35.point_from_proportion(0.55)[0], -2.42, 0.0])
        step5_tag.set_z_index(12)
        slashes[35] = self._slash(tiles[35], color=RED, stroke_width=2.8)

        self.play(Create(hop25_35), FadeIn(step5_tag, scale=0.88), run_time=0.45)
        self.play(self._to_crossed_hit(tiles[35], slashes[35]), run_time=0.28)
        self.play(
            FadeOut(hop25_35),
            FadeOut(step5_tag),
            FadeOut(ring5),
            self._to_prime(tiles[5]),
            self._to_crossed_dim(tiles[25], slashes[25]),
            self._to_crossed_dim(tiles[35], slashes[35]),
            run_time=0.35,
        )
        self.wait(1.5)

        # Beat 3E: Stop at sqrt(36) = 6
        ring7 = self._ring(tiles[7], color=GOLD)
        stop_lines = (
            VGroup(
                MathTex(r"p = 7 > \sqrt{36}", font_size=34, color=GOLD),
                MathTex(r"7^2 = 49 > 36", font_size=31, color=CYAN),
            )
            .arrange(DOWN, buff=0.28)
            .move_to(card_bg)
        )

        ghost49 = VGroup(
            DashedVMobject(
                RoundedRectangle(
                    width=tile_sz,
                    height=tile_sz,
                    corner_radius=tile_sz * 0.14,
                    stroke_color=GOLD,
                    stroke_width=2.2,
                ),
                num_dashes=16,
            ),
            Text("49", font_size=22, weight=BOLD, color=GOLD),
        ).move_to([1.15, tiles[36].get_y(), 0.0])

        past_arrow = Arrow(
            tiles[36].get_right() + RIGHT * 0.05,
            ghost49.get_left() + LEFT * 0.05,
            buff=0.0,
            color=GOLD,
            stroke_width=3.0,
            max_tip_length_to_length_ratio=0.28,
        )

        self._set_cue("7² = 49 > 36 — stop! Every remaining number is prime")
        self.play(
            Create(ring7),
            FadeOut(status_mobj, run_time=0.18),
            FadeIn(stop_lines, shift=UP * 0.06),
            GrowArrow(past_arrow),
            FadeIn(ghost49, scale=0.85),
            run_time=0.6,
        )
        self.wait(2.0)

        rem_primes = [7, 11, 13, 17, 19, 23, 29, 31]
        sum_lines = (
            VGroup(
                Text("All 11 primes found", font_size=22, color=TEXT_MUTED),
                MathTex(r"\text{Sum} = 160", font_size=42, color=PRIME_STROKE),
            )
            .arrange(DOWN, buff=0.26)
            .move_to(card_bg)
        )
        self.play(
            FadeOut(ring7),
            FadeOut(past_arrow),
            FadeOut(ghost49),
            FadeOut(stop_lines, run_time=0.2),
            card_bg.animate.set_stroke(PRIME_STROKE, width=2.4),
            FadeIn(sum_lines, scale=0.9),
            LaggedStart(
                *[self._to_prime(tiles[p]) for p in rem_primes], lag_ratio=0.08
            ),
            run_time=1.1,
        )
        self.wait(2.2)
        self._clear(run_time=0.4)

    # ------------------------------------------------------------------
    # Act 4: Odd-Only Sieve — Step-by-Step Visual Intuition (~34s)
    # ------------------------------------------------------------------
    def _act4_odd_only_sieve(self) -> None:
        hdr = self._header("3. Odd-Only Sieve")
        self.play(FadeIn(hdr, shift=DOWN * 0.08), run_time=0.35)

        # Beat 4A: Drop Evens -> Half Memory
        self._set_cue("Even numbers > 2 waste half the array — drop them")

        tile_sz = 0.70
        gap = 0.08
        pitch = tile_sz + gap
        strip_cx = 0.65
        xs = [strip_cx + (col - 6.5) * pitch for col in range(14)]

        top_y = 1.70
        bot_y = 0.80
        odd_y = 1.25

        init_tiles: dict[int, VGroup] = {}
        all_init = VGroup()
        for idx, n in enumerate(range(2, 30)):
            row, col = divmod(idx, 14)
            t = self._tile(str(n), size=tile_sz, font_size=22)
            t.move_to([xs[col], top_y if row == 0 else bot_y, 0.0])
            init_tiles[n] = t
            all_init.add(t)

        self.play(
            LaggedStart(*[FadeIn(t, scale=0.85) for t in all_init], lag_ratio=0.012),
            run_time=0.6,
        )
        self.wait(0.25)

        sum2_pill = self._pill(
            MathTex(r"\text{sum} = 2", font_size=25, color=PRIME_STROKE),
            fill="#0F2D1E",
            stroke=PRIME_STROKE,
            buff=0.12,
            stroke_width=2.0,
        )
        sum2_pill.to_edge(RIGHT, buff=0.55)
        sum2_pill.set_y(HEADER_Y)

        self.play(self._to_prime(init_tiles[2]), run_time=0.22)
        self.play(ReplacementTransform(init_tiles[2], sum2_pill), run_time=0.48)

        evens = list(range(4, 30, 2))
        odds = list(range(3, 30, 2))  # 14 odds: 3, 5, ..., 29

        self.play(
            *[
                AnimationGroup(
                    init_tiles[n][0]
                    .animate.set_fill("#3B1519", opacity=1.0)
                    .set_stroke(RED, width=2.0),
                    init_tiles[n][1].animate.set_color("#FCA5A5"),
                )
                for n in evens
            ],
            run_time=0.32,
        )

        odd_tiles: dict[int, VGroup] = {}
        glide_anims = []
        for idx, n in enumerate(odds):
            i = idx + 1
            odd_tiles[i] = init_tiles[n]
            glide_anims.append(init_tiles[n].animate.move_to([xs[idx], odd_y, 0.0]))

        drop_anims = [
            init_tiles[n].animate.shift(DOWN * 1.15).set_opacity(0.0) for n in evens
        ]
        self.play(*drop_anims, *glide_anims, run_time=0.8, rate_func=smooth)
        self.remove(*[init_tiles[n] for n in evens])

        half_pill = self._pill(
            Text("½ memory", font_size=21, weight=BOLD, color=CYAN),
            fill=PANEL_FILL,
            stroke=CYAN,
            buff=0.10,
            stroke_width=1.6,
        )
        half_pill.next_to(hdr, RIGHT, buff=0.35)
        half_pill.set_y(HEADER_Y)
        self.play(FadeIn(half_pill, scale=0.85), run_time=0.32)
        self.wait(1.8)

        # Beat 4B: Index Mapping 2i + 1
        self._set_cue("Index i stores the odd number 2i + 1")

        idx_y = 1.92
        idx_labels: dict[int, Text] = {}
        idx_group = VGroup()
        for i in range(1, 15):
            lbl = Text(str(i), font_size=20, weight=BOLD, color=CYAN).move_to(
                [xs[i - 1], idx_y, 0.0]
            )
            idx_labels[i] = lbl
            idx_group.add(lbl)

        lbl_x = xs[0] - tile_sz / 2 - 0.25
        row_i_lbl = (
            MathTex("i", font_size=28, color=CYAN)
            .move_to([0.0, idx_y, 0.0])
            .align_to(RIGHT * lbl_x, RIGHT)
        )
        row_v_lbl = (
            MathTex("2i + 1", font_size=24, color=TEXT_LIGHT)
            .move_to([0.0, odd_y, 0.0])
            .align_to(RIGHT * lbl_x, RIGHT)
        )

        self.play(
            FadeIn(row_i_lbl, shift=RIGHT * 0.08),
            FadeIn(row_v_lbl, shift=RIGHT * 0.08),
            LaggedStart(
                *[FadeIn(lbl, shift=DOWN * 0.08) for lbl in idx_group], lag_ratio=0.03
            ),
            run_time=0.65,
        )

        pair1_box = SurroundingRectangle(
            VGroup(idx_labels[1], odd_tiles[1]),
            buff=0.08,
            corner_radius=0.10,
            color=CYAN,
            stroke_width=2.4,
        )
        pair4_box = SurroundingRectangle(
            VGroup(idx_labels[4], odd_tiles[4]),
            buff=0.08,
            corner_radius=0.10,
            color=CYAN,
            stroke_width=2.4,
        )
        pair1_tag = self._pill(
            MathTex(r"2(1)+1 = 3", font_size=22, color=CYAN),
            fill=PANEL_FILL,
            stroke=CYAN,
            buff=0.09,
            stroke_width=1.4,
        ).move_to([xs[0], 0.20, 0.0])
        pair4_tag = self._pill(
            MathTex(r"2(4)+1 = 9", font_size=22, color=CYAN),
            fill=PANEL_FILL,
            stroke=CYAN,
            buff=0.09,
            stroke_width=1.4,
        ).move_to([xs[3], 0.20, 0.0])

        self.play(
            Create(pair1_box),
            Create(pair4_box),
            FadeIn(pair1_tag, shift=UP * 0.06),
            FadeIn(pair4_tag, shift=UP * 0.06),
            run_time=0.45,
        )
        self.wait(1.8)
        self.play(
            FadeOut(pair1_box),
            FadeOut(pair4_box),
            FadeOut(pair1_tag),
            FadeOut(pair4_tag),
            run_time=0.3,
        )

        # Beat 4C: Why Step +2p Becomes +p in Index
        self._set_cue("Each +1 in index adds +2 to the value")

        adj_box1 = self._ring(odd_tiles[1], color=CYAN, stroke_width=2.6)
        adj_box2 = self._ring(odd_tiles[2], color=CYAN, stroke_width=2.6)
        arc_plus1 = CurvedArrow(
            idx_labels[1].get_top() + UP * 0.10,
            idx_labels[2].get_top() + UP * 0.10,
            angle=-0.65,
            color=CYAN,
            stroke_width=2.8,
            tip_length=0.13,
        )
        lbl_plus1 = MathTex(r"+1", font_size=24, color=CYAN).next_to(
            arc_plus1.point_from_proportion(0.5), UP, buff=0.08
        )
        arc_plus2 = CurvedArrow(
            odd_tiles[1].get_bottom() + DOWN * 0.12,
            odd_tiles[2].get_bottom() + DOWN * 0.12,
            angle=0.65,
            color=TEXT_LIGHT,
            stroke_width=2.8,
            tip_length=0.13,
        )
        lbl_plus2 = MathTex(r"+2", font_size=24, color=TEXT_LIGHT).next_to(
            arc_plus2.point_from_proportion(0.5), DOWN, buff=0.08
        )

        self.play(
            Create(adj_box1),
            Create(adj_box2),
            Create(arc_plus1),
            FadeIn(lbl_plus1, scale=0.85),
            Create(arc_plus2),
            FadeIn(lbl_plus2, scale=0.85),
            run_time=0.5,
        )
        self.wait(1.8)

        self._set_cue("So stepping +2p in value is just +p in index")
        equiv = MathTex(
            r"\Delta\text{val} = ",
            r"+2p",
            r"\quad \Longleftrightarrow \quad",
            r"\Delta j = +p = 2i + 1",
            font_size=34,
            color=TEXT_LIGHT,
        )
        equiv[1].set_color(RED)
        equiv[3].set_color(CYAN)
        equiv_pill = self._pill(
            equiv, fill=PANEL_FILL, stroke=PANEL_STROKE, buff=0.20, stroke_width=1.8
        ).move_to(DOWN * 1.30)

        self.play(FadeIn(equiv_pill, shift=UP * 0.10), run_time=0.4)
        self.wait(2.2)
        self.play(
            FadeOut(adj_box1),
            FadeOut(adj_box2),
            FadeOut(arc_plus1),
            FadeOut(lbl_plus1),
            FadeOut(arc_plus2),
            FadeOut(lbl_plus2),
            FadeOut(equiv_pill),
            run_time=0.3,
        )

        # Beat 4D: Where Does p^2 Land? Aligned Proof!
        self._set_cue("Now find the index j where p² lands")

        ring_i1 = self._ring(odd_tiles[1], color=GOLD)
        ring_j4 = self._ring(odd_tiles[4], color=GOLD)
        arc_3sq = CurvedArrow(
            idx_labels[1].get_top() + UP * 0.08,
            idx_labels[4].get_top() + UP * 0.08,
            angle=-0.38,
            color=GOLD,
            stroke_width=3.0,
            tip_length=0.16,
        )
        lbl_3sq = self._pill(
            MathTex(r"3^2 = 9", font_size=21, color=GOLD),
            fill=BG_COLOR,
            stroke=GOLD,
            buff=0.06,
            stroke_width=1.4,
        ).next_to(arc_3sq.point_from_proportion(0.5), UP, buff=0.07)

        ring_i2 = self._ring(odd_tiles[2], color=GOLD)
        ring_j12 = self._ring(odd_tiles[12], color=GOLD)
        arc_5sq = CurvedArrow(
            odd_tiles[2].get_bottom() + DOWN * 0.09,
            odd_tiles[12].get_bottom() + DOWN * 0.09,
            angle=0.14,
            color=GOLD,
            stroke_width=3.0,
            tip_length=0.17,
        )
        lbl_5sq = self._pill(
            MathTex(r"5^2 = 25", font_size=21, color=GOLD),
            fill=BG_COLOR,
            stroke=GOLD,
            buff=0.06,
            stroke_width=1.4,
        ).next_to(arc_5sq.point_from_proportion(0.5), DOWN, buff=0.07)

        self.play(
            Create(ring_i1),
            Create(arc_3sq),
            FadeIn(lbl_3sq, scale=0.85),
            Create(ring_j4),
            run_time=0.48,
        )
        self.play(
            Create(ring_i2),
            Create(arc_5sq),
            FadeIn(lbl_5sq, scale=0.85),
            Create(ring_j12),
            run_time=0.5,
        )
        self.wait(1.4)

        # Vertically aligned 2-line visual match on left; pill & concrete checks on right
        eq_x = -3.95
        y_ref = -0.70
        y_step = -1.62

        def align_by_eq(tex: MathTex, y: float) -> MathTex:
            tex.shift([eq_x - tex[1].get_x(), y - tex[1].get_y(), 0.0])
            return tex

        step3 = align_by_eq(
            MathTex(
                r"p^2",
                r"=",
                r"2 \cdot \big[\;\;",
                r"2i(i+1)",
                r"\;\;\big] + 1",
                font_size=36,
                color=TEXT_LIGHT,
            ),
            y_step,
        )
        step3[0].set_color(GOLD)
        step3[3].set_color(CYAN)

        ref_line = align_by_eq(
            MathTex(
                r"\text{value}",
                r"=",
                r"2 \cdot \big[\;\;",
                r"j",
                r"\;\;\big] + 1",
                font_size=36,
                color=TEXT_LIGHT,
            ),
            y_ref,
        )
        ref_line[0].set_color(TEXT_MUTED)
        ref_line[3].set_color(CYAN)

        # Build aligned target for ref_line so j sits dead-center directly above 2i(i+1)
        ref_aligned = ref_line.copy()
        ref_aligned[2].shift(
            RIGHT * (step3[2].get_left()[0] - ref_aligned[2].get_left()[0])
        )
        ref_aligned[3].shift(RIGHT * (step3[3].get_x() - ref_aligned[3].get_x()))
        ref_aligned[4].shift(
            RIGHT * (step3[4].get_left()[0] - ref_aligned[4].get_left()[0])
        )

        step1 = align_by_eq(
            MathTex(r"p^2", r"=", r"(2i + 1)^2", font_size=36, color=TEXT_LIGHT),
            y_step,
        )
        step1[0].set_color(GOLD)

        step2 = align_by_eq(
            MathTex(r"p^2", r"=", r"4i^2 + 4i + 1", font_size=36, color=TEXT_LIGHT),
            y_step,
        )
        step2[0].set_color(GOLD)

        self.play(
            FadeIn(ref_line, shift=UP * 0.08),
            FadeIn(step1, shift=UP * 0.08),
            run_time=0.42,
        )
        self.wait(1.0)
        self.play(ReplacementTransform(step1, step2), run_time=0.45)
        self.wait(1.0)
        self.play(
            ReplacementTransform(step2, step3),
            Transform(ref_line, ref_aligned),
            run_time=0.5,
        )

        match_box = SurroundingRectangle(
            VGroup(ref_line[3], step3[3]),
            buff=0.08,
            corner_radius=0.10,
            color=CYAN,
            stroke_width=2.0,
            fill_color=CYAN,
            fill_opacity=0.09,
        )
        match_box.set_z_index(-1)
        j_eq = MathTex(r"j", r"=", r"2i(i+1)", font_size=36, color=CYAN)
        j_eq[1].set_color(TEXT_LIGHT)
        j_pill = self._pill(
            j_eq, fill=PANEL_FILL, stroke=CYAN, buff=0.15, stroke_width=2.2
        ).move_to([3.80, -0.68, 0.0])

        self._set_cue("Match the pattern: p² sits at index j = 2i(i + 1)")
        self.play(Create(match_box), FadeIn(j_pill, scale=0.88), run_time=0.45)
        self.wait(1.8)

        chk1 = MathTex(
            r"i = 1 \;\to\; j = 2(1)(2) = 4", font_size=27, color=TEXT_LIGHT
        ).move_to([3.80, -1.48, 0.0])
        chk2 = MathTex(
            r"i = 2 \;\to\; j = 2(2)(3) = 12", font_size=27, color=TEXT_LIGHT
        ).move_to([3.80, -2.06, 0.0])

        self.play(
            FadeIn(chk1, shift=UP * 0.06),
            Indicate(idx_labels[4], color=GOLD, scale_factor=1.45),
            Indicate(odd_tiles[4], color=GOLD, scale_factor=1.12),
            run_time=0.52,
        )
        self.play(
            FadeIn(chk2, shift=UP * 0.06),
            Indicate(idx_labels[12], color=GOLD, scale_factor=1.45),
            Indicate(odd_tiles[12], color=GOLD, scale_factor=1.12),
            run_time=0.52,
        )
        self.wait(1.8)

        self.play(
            FadeOut(ref_line),
            FadeOut(step3),
            FadeOut(match_box),
            FadeOut(j_pill),
            FadeOut(chk1),
            FadeOut(chk2),
            FadeOut(arc_3sq),
            FadeOut(lbl_3sq),
            FadeOut(arc_5sq),
            FadeOut(lbl_5sq),
            FadeOut(ring_i1),
            FadeOut(ring_j4),
            FadeOut(ring_i2),
            FadeOut(ring_j12),
            run_time=0.35,
        )

        # Beat 4E: Watch It Run!
        formula_content = MathTex(
            r"\text{start: } ",
            r"j = 2i(i+1)",
            r"\quad|\quad",
            r"\text{step: } ",
            r"+(2i+1)",
            font_size=29,
            color=TEXT_LIGHT,
        )
        formula_content[1].set_color(CYAN)
        formula_content[2].set_color(TEXT_MUTED)
        formula_content[4].set_color(GOLD)
        formula_pill = self._pill(
            formula_content,
            fill=PANEL_FILL,
            stroke=PANEL_STROKE,
            buff=0.16,
            stroke_width=1.8,
        ).move_to([0.0, -1.75, 0.0])

        self.play(FadeIn(formula_pill, shift=UP * 0.08), run_time=0.3)

        self._set_cue("i = 1 (p = 3): start at j = 4, hop by +3")
        odd_slashes: dict[int, Line] = {}
        ring_p3 = self._ring(odd_tiles[1], color=GOLD)
        odd_slashes[4] = self._slash(odd_tiles[4], color=RED, stroke_width=2.8)
        self.play(Create(ring_p3), run_time=0.22)
        self.play(self._to_crossed_hit(odd_tiles[4], odd_slashes[4]), run_time=0.26)

        hop_arcs = VGroup()
        hop_tags = VGroup()
        for src, dst in [(4, 7), (7, 10), (10, 13)]:
            arc = CurvedArrow(
                odd_tiles[src].get_bottom() + DOWN * 0.08,
                odd_tiles[dst].get_bottom() + DOWN * 0.08,
                angle=0.46,
                color=RED,
                stroke_width=2.8,
                tip_length=0.15,
            )
            tag = MathTex(r"+3", font_size=23, color=CYAN).next_to(
                arc.point_from_proportion(0.5), DOWN, buff=0.07
            )
            hop_arcs.add(arc)
            hop_tags.add(tag)
            odd_slashes[dst] = self._slash(odd_tiles[dst], color=RED, stroke_width=2.8)
            self.play(
                Create(arc),
                FadeIn(tag, scale=0.85),
                self._to_crossed_hit(odd_tiles[dst], odd_slashes[dst]),
                run_time=0.35,
            )

        self.play(
            FadeOut(ring_p3),
            self._to_prime(odd_tiles[1]),
            *[
                self._to_crossed_dim(odd_tiles[j], odd_slashes[j])
                for j in (4, 7, 10, 13)
            ],
            run_time=0.32,
        )
        self.wait(1.5)
        self.play(FadeOut(hop_arcs), FadeOut(hop_tags), run_time=0.22)

        self._set_cue("i = 2 (p = 5): start at j = 12 (value 25)")
        ring_p5 = self._ring(odd_tiles[2], color=GOLD)
        jump5 = CurvedArrow(
            odd_tiles[2].get_bottom() + DOWN * 0.09,
            odd_tiles[12].get_bottom() + DOWN * 0.09,
            angle=0.16,
            color=GOLD,
            stroke_width=3.0,
            tip_length=0.17,
        )
        odd_slashes[12] = self._slash(odd_tiles[12], color=RED, stroke_width=2.8)
        self.play(Create(ring_p5), run_time=0.2)
        self.play(Create(jump5), run_time=0.4)
        self.play(self._to_crossed_hit(odd_tiles[12], odd_slashes[12]), run_time=0.26)
        self.play(
            FadeOut(jump5),
            FadeOut(ring_p5),
            self._to_prime(odd_tiles[2]),
            self._to_crossed_dim(odd_tiles[12], odd_slashes[12]),
            run_time=0.32,
        )
        self.wait(1.5)

        self._set_cue("Stop at √N — sum 2 plus all uncrossed odds")
        rem_odd_indices = [3, 5, 6, 8, 9, 11, 14]  # 7, 11, 13, 17, 19, 23, 29
        self.play(
            Indicate(sum2_pill, color=PRIME_STROKE, scale_factor=1.10),
            LaggedStart(
                *[self._to_prime(odd_tiles[i]) for i in rem_odd_indices], lag_ratio=0.07
            ),
            run_time=0.8,
        )
        self.wait(2.2)
        self._clear(run_time=0.32)

    # ------------------------------------------------------------------
    # Act 5: Finale (~7s)
    # ------------------------------------------------------------------
    def _act5_finale(self) -> None:
        hdr = self._header("Result")
        self.play(FadeIn(hdr, shift=DOWN * 0.08), run_time=0.35)
        self._set_cue("Same primes, half the memory, orders of magnitude faster")

        bar_x0 = -2.85
        y_top = 1.68
        y_bot = 0.62

        lbl_td = Text(
            "Trial Division", font_size=25, weight=BOLD, color=TEXT_LIGHT
        ).move_to([0.0, y_top, 0.0])
        lbl_td.align_to(RIGHT * (bar_x0 - 0.30), RIGHT)

        lbl_os = Text(
            "Odd-Only Sieve", font_size=25, weight=BOLD, color=PRIME_STROKE
        ).move_to([0.0, y_bot, 0.0])
        lbl_os.align_to(RIGHT * (bar_x0 - 0.30), RIGHT)

        red_start = Rectangle(
            width=0.04, height=0.52, fill_color=RED, fill_opacity=0.95, stroke_width=0
        ).move_to([bar_x0 + 0.02, y_top, 0.0])
        red_end = (
            RoundedRectangle(
                width=4.00,
                height=0.52,
                corner_radius=0.08,
                fill_color=RED,
                fill_opacity=0.92,
                stroke_color="#FCA5A5",
                stroke_width=1.5,
            )
            .align_to(red_start, LEFT)
            .set_y(y_top)
        )
        red_val = Text(
            "> 20M ÷ (1M)   •   > 200M ÷ (5M)",
            font_size=22,
            weight=BOLD,
            color="#FCA5A5",
        ).next_to(red_end, RIGHT, buff=0.22)
        if red_val.get_right()[0] > 6.45:
            red_val.scale_to_fit_width(6.45 - red_val.get_left()[0]).next_to(
                red_end, RIGHT, buff=0.20
            )

        grn_start = Rectangle(
            width=0.04,
            height=0.52,
            fill_color=PRIME_STROKE,
            fill_opacity=0.95,
            stroke_width=0,
        ).move_to([bar_x0 + 0.02, y_bot, 0.0])
        grn_end = (
            RoundedRectangle(
                width=0.55,
                height=0.52,
                corner_radius=0.08,
                fill_color=PRIME_FILL,
                fill_opacity=1.0,
                stroke_color=PRIME_STROKE,
                stroke_width=2.0,
            )
            .align_to(grn_start, LEFT)
            .set_y(y_bot)
        )

        mem_badge = self._pill(
            Text("½ memory", font_size=20, weight=BOLD, color=CYAN),
            fill=PANEL_FILL,
            stroke=CYAN,
            buff=0.09,
            stroke_width=1.5,
        ).next_to(grn_end, RIGHT, buff=0.22)

        grn_val = Text(
            "< 1 s  (N = 2,000,000)", font_size=23, weight=BOLD, color=PRIME_STROKE
        ).next_to(mem_badge, RIGHT, buff=0.24)

        self.play(FadeIn(lbl_td), FadeIn(lbl_os), run_time=0.35)
        self.add(red_start, grn_start)
        self.play(
            Transform(red_start, red_end),
            Transform(grn_start, grn_end),
            FadeIn(red_val, shift=RIGHT * 0.12),
            FadeIn(mem_badge, scale=0.85),
            FadeIn(grn_val, shift=RIGHT * 0.12),
            run_time=0.9,
        )

        ans = MathTex(
            r"\sum_{p < 2\,000\,000} p \;=\; ",
            r"142\,913\,828\,922",
            font_size=50,
            color=TEXT_LIGHT,
        )
        ans[1].set_color(GOLD)
        if ans.width > 11.6:
            ans.scale_to_fit_width(11.6)
        ans.move_to(DOWN * 1.32)

        glow_outer = SurroundingRectangle(
            ans,
            buff=0.34,
            corner_radius=0.22,
            fill_color=GOLD,
            fill_opacity=0.06,
            stroke_color=GOLD,
            stroke_width=1.2,
            stroke_opacity=0.35,
        )
        glow_inner = SurroundingRectangle(
            ans,
            buff=0.22,
            corner_radius=0.16,
            fill_color="#141C2B",
            fill_opacity=0.96,
            stroke_color=GOLD,
            stroke_width=2.6,
        )
        ans_group = VGroup(glow_outer, glow_inner, ans)

        self.wait(0.35)
        self.play(FadeIn(ans_group, scale=0.9), run_time=0.7)
        self.play(
            Indicate(ans[1], color=PRIME_STROKE, scale_factor=1.05), run_time=0.65
        )
        self.wait(3.0)


if __name__ == "__main__":
    cases = [
        (10, 17),
        (30, 129),
        (36, 160),
        (2_000_000, 142_913_828_922),
    ]
    for n, expected in cases:
        basic = sieve_basic(n)
        odd = sieve_odd(n)
        assert basic == expected, f"sieve_basic({n}) = {basic}, expected {expected}"
        assert odd == expected, f"sieve_odd({n}) = {odd}, expected {expected}"
    print(
        "All sieve assertions passed: 10->17, 30->129, 36->160, 2_000_000->142_913_828_922"
    )
