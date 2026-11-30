import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np


PALETTE = {
    "bg": (252, 253, 255),
    "panel": (255, 255, 255),
    "border": (210, 218, 226),
    "grid": (232, 237, 243),
    "text": (24, 33, 47),
    "muted": (92, 106, 125),
    "red": (214, 48, 49),
    "orange": (230, 115, 0),
    "yellow": (212, 160, 23),
    "green": (33, 140, 84),
    "blue": (25, 103, 210),
    "purple": (132, 58, 198),
    "teal": (0, 150, 166),
    "dark": (45, 55, 72),
}


def load_font(size=16, bold=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def value_to_heatmap_rgb(val, vmin=0.0, vmax=1.0):
    t = float(np.clip((val - vmin) / max(1e-8, vmax - vmin), 0.0, 1.0))
    stops = [
        (0.0, (28, 78, 158)),
        (0.25, (72, 158, 214)),
        (0.50, (245, 238, 175)),
        (0.75, (238, 133, 62)),
        (1.0, (178, 28, 36)),
    ]
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t <= t1:
            u = (t - t0) / max(1e-8, t1 - t0)
            return tuple(int(round(c0[j] + u * (c1[j] - c0[j]))) for j in range(3))
    return stops[-1][1]


class CanvasFigure:
    def __init__(self, width=1500, height=820):
        self.width = width
        self.height = height
        self.img = Image.new("RGB", (width, height), PALETTE["bg"])
        self.draw = ImageDraw.Draw(self.img)
        self.font_title = load_font(23, bold=True)
        self.font_sub = load_font(17, bold=True)
        self.font_label = load_font(15, bold=False)
        self.font_tick = load_font(13, bold=False)
        self.font_small = load_font(12, bold=False)

    def add_header(self, title, subtitle=""):
        self.draw.text((40, 22), title, fill=PALETTE["text"], font=self.font_title)
        if subtitle:
            self.draw.text((40, 54), subtitle, fill=PALETTE["muted"], font=self.font_label)

    def draw_line_panel(
        self,
        box,
        title,
        xlabel,
        ylabel,
        xlim,
        ylim,
        series,
        xticks=None,
        yticks=None,
        hline=None,
        vline=None,
        legend_pos="top_right",
    ):
        x0, y0, x1, y1 = box
        self.draw.rectangle([x0, y0, x1, y1], fill=PALETTE["panel"], outline=PALETTE["border"], width=2)
        self.draw.text((x0 + 4, y0 - 28), title, fill=PALETTE["text"], font=self.font_sub)

        xmin, xmax = xlim
        ymin, ymax = ylim

        def to_px(xv, yv):
            px = x0 + ((xv - xmin) / max(1e-8, xmax - xmin)) * (x1 - x0)
            py = y1 - ((yv - ymin) / max(1e-8, ymax - ymin)) * (y1 - y0)
            return float(np.clip(px, x0, x1)), float(np.clip(py, y0, y1))

        if xticks is None:
            xticks = np.linspace(xmin, xmax, 6)
        if yticks is None:
            yticks = np.linspace(ymin, ymax, 6)

        for xv in xticks:
            px, _ = to_px(xv, ymin)
            self.draw.line([(px, y0), (px, y1)], fill=PALETTE["grid"], width=1)
            lbl = f"{xv:.1f}" if abs(xv - round(xv)) > 1e-4 else f"{int(round(xv))}"
            self.draw.text((px - 12, y1 + 8), lbl, fill=PALETTE["muted"], font=self.font_tick)

        for yv in yticks:
            _, py = to_px(xmin, yv)
            self.draw.line([(x0, py), (x1, py)], fill=PALETTE["grid"], width=1)
            lbl = f"{yv:.2f}" if (ymax - ymin) < 1.2 else f"{yv:.1f}"
            self.draw.text((x0 - 46, py - 7), lbl, fill=PALETTE["muted"], font=self.font_tick)

        if hline is not None and ymin <= hline <= ymax:
            _, py = to_px(xmin, hline)
            self.draw.line([(x0, py), (x1, py)], fill=PALETTE["muted"], width=2)

        if vline is not None and xmin <= vline <= xmax:
            px, _ = to_px(vline, ymin)
            self.draw.line([(px, y0), (px, y1)], fill=PALETTE["purple"], width=2)

        for item in series:
            xs = np.asarray(item["x"], dtype=float)
            ys = np.asarray(item["y"], dtype=float)
            col = item.get("color", PALETTE["blue"])
            lw = item.get("width", 3)
            band = item.get("band", None)

            if band is not None:
                b_arr = np.asarray(band, dtype=float)
                for i in range(len(xs) - 1):
                    pxa, pya_hi = to_px(xs[i], ys[i] + b_arr[i])
                    pxb, pyb_hi = to_px(xs[i + 1], ys[i + 1] + b_arr[i + 1])
                    _, pya_lo = to_px(xs[i], ys[i] - b_arr[i])
                    _, pyb_lo = to_px(xs[i + 1], ys[i + 1] - b_arr[i + 1])
                    tint = tuple(int(0.22 * col[c] + 0.78 * 255) for c in range(3))
                    self.draw.polygon([(pxa, pya_hi), (pxb, pyb_hi), (pxb, pyb_lo), (pxa, pya_lo)], fill=tint)

            pts = [to_px(xv, yv) for xv, yv in zip(xs, ys)]
            if len(pts) >= 2:
                self.draw.line(pts, fill=col, width=lw)
            if item.get("markers", False):
                r = 4
                for px, py in pts:
                    self.draw.ellipse([px - r, py - r, px + r, py + r], fill=col, outline=(255, 255, 255))

        self.draw.rectangle([x0, y0, x1, y1], outline=PALETTE["border"], width=2)
        self.draw.text(((x0 + x1) // 2 - len(xlabel) * 3, y1 + 30), xlabel, fill=PALETTE["text"], font=self.font_label)

        labeled = [s for s in series if s.get("label")]
        if labeled:
            leg_w = max(len(s["label"]) for s in labeled) * 7 + 38
            leg_h = len(labeled) * 21 + 12
            if legend_pos == "top_right":
                lx, ly = x1 - leg_w - 12, y0 + 12
            elif legend_pos == "bottom_right":
                lx, ly = x1 - leg_w - 12, y1 - leg_h - 12
            elif legend_pos == "top_left":
                lx, ly = x0 + 12, y0 + 12
            else:
                lx, ly = x0 + 12, y1 - leg_h - 12

            self.draw.rectangle([lx, ly, lx + leg_w, ly + leg_h], fill=(248, 250, 252), outline=PALETTE["border"])
            for idx, s in enumerate(labeled):
                cy = ly + 13 + idx * 21
                self.draw.line([(lx + 10, cy), (lx + 28, cy)], fill=s.get("color", PALETTE["blue"]), width=3)
                self.draw.text((lx + 34, cy - 7), s["label"], fill=PALETTE["text"], font=self.font_small)

    def draw_heatmap_panel(self, box, title, xlabel, ylabel, matrix, xvals, yvals, vmin=0.0, vmax=1.0):
        x0, y0, x1, y1 = box
        self.draw.text((x0 + 4, y0 - 28), title, fill=PALETTE["text"], font=self.font_sub)

        nr, nc = matrix.shape
        cw = (x1 - x0) / float(nc)
        ch = (y1 - y0) / float(nr)

        for r in range(nr):
            for c in range(nc):
                rgb = value_to_heatmap_rgb(matrix[r, c], vmin, vmax)
                rx0 = int(round(x0 + c * cw))
                ry0 = int(round(y1 - (r + 1) * ch))
                rx1 = int(round(x0 + (c + 1) * cw))
                ry1 = int(round(y1 - r * ch))
                self.draw.rectangle([rx0, ry0, rx1, ry1], fill=rgb)

        self.draw.rectangle([x0, y0, x1, y1], outline=PALETTE["border"], width=2)

        for idx in np.linspace(0, nc - 1, 5, dtype=int):
            px = x0 + (idx + 0.5) * cw
            self.draw.text((px - 12, y1 + 8), f"{xvals[idx]:.1f}", fill=PALETTE["muted"], font=self.font_tick)

        for idx in np.linspace(0, nr - 1, 5, dtype=int):
            py = y1 - (idx + 0.5) * ch
            self.draw.text((x0 - 42, py - 7), f"{yvals[idx]:.2f}", fill=PALETTE["muted"], font=self.font_tick)

        self.draw.text(((x0 + x1) // 2 - len(xlabel) * 3, y1 + 30), xlabel, fill=PALETTE["text"], font=self.font_label)

    def draw_bar_panel(self, box, title, ylabel, categories, group_data, ylim=(0.0, 1.0)):
        x0, y0, x1, y1 = box
        self.draw.rectangle([x0, y0, x1, y1], fill=PALETTE["panel"], outline=PALETTE["border"], width=2)
        self.draw.text((x0 + 4, y0 - 28), title, fill=PALETTE["text"], font=self.font_sub)

        ymin, ymax = ylim
        for yv in np.linspace(ymin, ymax, 6):
            py = y1 - ((yv - ymin) / max(1e-8, ymax - ymin)) * (y1 - y0)
            self.draw.line([(x0, py), (x1, py)], fill=PALETTE["grid"], width=1)
            self.draw.text((x0 - 44, py - 7), f"{yv:.2f}", fill=PALETTE["muted"], font=self.font_tick)

        n_cats = len(categories)
        n_groups = len(group_data)
        slot_w = (x1 - x0) / float(n_cats)
        bar_w = (slot_w * 0.68) / max(1, n_groups)

        for c_idx, cat in enumerate(categories):
            base_x = x0 + c_idx * slot_w + slot_w * 0.16
            for g_idx, g in enumerate(group_data):
                val = g["values"][c_idx]
                bx0 = base_x + g_idx * bar_w
                bx1 = bx0 + bar_w - 3
                by1 = y1
                by0 = y1 - ((val - ymin) / max(1e-8, ymax - ymin)) * (y1 - y0)
                self.draw.rectangle([bx0, by0, bx1, by1], fill=g["color"], outline=PALETTE["dark"])
                self.draw.text((bx0 + 2, by0 - 16), f"{val:.2f}", fill=PALETTE["text"], font=self.font_small)

            self.draw.text((base_x + 4, y1 + 10), cat, fill=PALETTE["text"], font=self.font_tick)

        lx, ly = x1 - 245, y0 + 12
        self.draw.rectangle([lx, ly, lx + 208, ly + len(group_data) * 22 + 10], fill=(248, 250, 252), outline=PALETTE["border"])
        for idx, g in enumerate(group_data):
            cy = ly + 10 + idx * 22
            self.draw.rectangle([lx + 10, cy, lx + 24, cy + 12], fill=g["color"])
            self.draw.text((lx + 32, cy - 1), g["label"], fill=PALETTE["text"], font=self.font_small)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.img.save(path, format="PNG")
