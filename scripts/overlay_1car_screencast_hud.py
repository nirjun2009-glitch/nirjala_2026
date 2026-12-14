#!/usr/bin/env python3
"""Crop the Unity Editor clutter from the 1-car 10-lap screencast and overlay a live telemetry + lap HUD."""

import argparse
import math
import os
import shutil
import sqlite3
import struct
import subprocess
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAW_VID = "/home/user/Videos/Screencasts/Screencast from 12-15-2026 01:55:31 AM.webm"
BAG_DB = "/home/user/.gemini/antigravity/scratch/f1tenth_track5_1car_github/rosbags/track5_test1_10laps_20261215_015528/track5_test1_10laps_20261215_015528_0.db3"
OUT_VID = "/home/user/.gemini/antigravity/scratch/f1tenth_track5_1car_github/videos/06_screencast_1car_10laps_hud.mp4"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

# Exact verified lap durations from results/test1_10laps_run.log (first lap +0.25s after bag t0)
LAPS = [28.450, 28.300, 28.300, 28.500, 28.500, 28.200, 28.300, 28.300, 28.150, 28.250]
BAG_OFFSET_SEC = 2.15


def load_speeds():
    conn = sqlite3.connect(f"file:{BAG_DB}?mode=ro", uri=True)
    cur = conn.cursor()
    tid = cur.execute("SELECT id FROM topics WHERE name=?", ("/autodrive/f1tenth_1/ips",)).fetchone()[0]
    rows = cur.execute("SELECT timestamp, data FROM messages WHERE topic_id=? ORDER BY timestamp", (tid,)).fetchall()
    conn.close()
    t0 = rows[0][0]
    pts = np.array([((t - t0) / 1e9, *struct.unpack_from("<ddd", d, 4)[:2]) for t, d in rows])
    spd = np.zeros(len(pts))
    for i in range(1, len(pts)):
        dt = max(1e-3, pts[i, 0] - pts[i - 1, 0])
        spd[i] = min(3.5, math.hypot(pts[i, 1] - pts[i - 1, 1], pts[i, 2] - pts[i - 1, 2]) / dt)
    spd = np.convolve(spd, np.ones(5) / 5.0, mode="same")
    return pts[:, 0], spd


def render_hud_strip(t_vid, spd_t, spd_v):
    t_bag = t_vid + BAG_OFFSET_SEC
    canvas = Image.new("RGB", (1280, 156), (13, 17, 24))
    draw = ImageDraw.Draw(canvas)

    f_hdr = ImageFont.truetype(FONT_BOLD, 15)
    f_spd = ImageFont.truetype(FONT_MONO_B, 28)
    f_lap_hdr = ImageFont.truetype(FONT_MONO_B, 16)
    f_sm = ImageFont.truetype(FONT_MONO, 13)
    f_card_t = ImageFont.truetype(FONT_BOLD, 13)
    f_card_v = ImageFont.truetype(FONT_MONO_B, 16)

    # Top accent divider
    draw.line([(0, 0), (1280, 0)], fill=(50, 205, 255), width=2)

    idx = int(np.argmin(np.abs(spd_t - t_bag)))
    cur_spd = float(spd_v[idx]) if t_bag <= spd_t[-1] else 0.0

    # Lap durations summed start ~0.25s after bag t0
    cum = np.cumsum(LAPS) + 0.25
    done_laps = int(np.sum(cum <= t_bag + 0.05))
    if done_laps < len(LAPS):
        prev_end = 0.25 if done_laps == 0 else float(cum[done_laps - 1])
        cur_lap_t = max(0.0, t_bag - prev_end)
        lap_status = f"LAP {done_laps + 1}/10   {cur_lap_t:5.2f} s"
        status_col = (255, 215, 90)
    else:
        lap_status = "FINISHED 10 / 10 LAPS"
        status_col = (80, 255, 160)

    # Left telemetry card
    draw.rounded_rectangle((12, 10, 352, 146), radius=10, fill=(20, 26, 36), outline=(55, 70, 92), width=1)
    draw.text((24, 18), "F1TENTH TRACK 5  |  1-CAR TEST 1", font=f_hdr, fill=(75, 215, 255))
    draw.text((24, 42), f"Speed: {cur_spd:4.2f} m/s", font=f_spd, fill=(255, 255, 255))
    draw.text((24, 78), lap_status, font=f_lap_hdr, fill=status_col)
    best_so_far = min(LAPS[:done_laps]) if done_laps > 0 else None
    best_str = f"Best: {best_so_far:.3f} s" if best_so_far else "Best: ---"
    draw.text((24, 104), f"{best_str}  |  Test 2 Best: 20.900 s", font=f_sm, fill=(210, 222, 238))
    draw.text((24, 123), "Collisions: 0  |  Min clr: 0.177 m", font=f_sm, fill=(95, 245, 165))

    # Right 5x2 grid for Laps 1..10
    gx0, gy0 = 366, 10
    cw, ch = 174, 62
    gap_x, gap_y = 8, 12
    for i in range(10):
        col_i = i % 5
        row_i = i // 5
        x0 = gx0 + col_i * (cw + gap_x)
        y0 = gy0 + row_i * (ch + gap_y)
        x1, y1 = x0 + cw, y0 + ch

        if i < done_laps:
            val = LAPS[i]
            is_best = abs(val - best_so_far) < 1e-4
            fill = (18, 48, 36) if is_best else (22, 29, 40)
            outline = (80, 255, 160) if is_best else (68, 84, 106)
            tcol = (120, 255, 180) if is_best else (175, 190, 210)
            vcol = (95, 255, 170) if is_best else (245, 248, 252)
            tag = " ★BEST" if is_best else ""
            val_txt = f"{val:6.3f} s{tag}"
        elif i == done_laps:
            fill = (42, 36, 18)
            outline = (255, 210, 80)
            tcol = (255, 220, 100)
            vcol = (255, 225, 120)
            val_txt = f"{cur_lap_t:5.2f} s..."
        else:
            fill = (17, 22, 30)
            outline = (44, 54, 68)
            tcol = (110, 122, 138)
            vcol = (110, 122, 138)
            val_txt = "---"

        draw.rounded_rectangle((x0, y0, x1, y1), radius=8, fill=fill, outline=outline, width=2 if (i < done_laps and abs(LAPS[i] - best_so_far) < 1e-4) or i == done_laps else 1)
        draw.text((x0 + 10, y0 + 8), f"LAP {i + 1}", font=f_card_t, fill=tcol)
        draw.text((x0 + 10, y0 + 29), val_txt, font=f_card_v, fill=vcol)

    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()

    spd_t, spd_v = load_speeds()

    if args.preview:
        bg = Image.open("/home/user/.gemini/antigravity/brain/fa58762f-35bd-4297-8f69-91e606d49649/scratch/sc_t281.png")
        game = bg.crop((364, 159, 1464, 643)).resize((1280, 564), Image.LANCZOS)
        hud = render_hud_strip(281.5, spd_t, spd_v)
        out = Image.new("RGB", (1280, 720))
        out.paste(game, (0, 0))
        out.paste(hud, (0, 564))
        prev = "/home/user/.gemini/antigravity/brain/fa58762f-35bd-4297-8f69-91e606d49649/scratch/hud_1car_preview.png"
        out.save(prev)
        print("Saved preview:", prev)
        return

    fps_hud = 5
    dur = 282.6
    n_hud = int(math.ceil(dur * fps_hud))
    tmp = tempfile.mkdtemp(prefix="hud1car_")
    print(f"Rendering {n_hud} HUD strip frames at {fps_hud} fps...")
    for i in range(n_hud):
        strip = render_hud_strip(i / float(fps_hud), spd_t, spd_v)
        strip.save(os.path.join(tmp, f"strip_{i:04d}.png"), compress_level=1)

    cmd = [
        "ffmpeg", "-y",
        "-i", RAW_VID,
        "-framerate", str(fps_hud), "-i", os.path.join(tmp, "strip_%04d.png"),
        "-filter_complex", "[0:v]fps=15,crop=1100:484:364:159,scale=1280:564:flags=lanczos[top];[1:v]fps=15[bot];[top][bot]vstack=inputs=2:shortest=1[out]",
        "-map", "[out]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
        OUT_VID,
    ]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp)
    print("Saved:", OUT_VID)


if __name__ == "__main__":
    main()
