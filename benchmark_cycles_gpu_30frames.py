"""
NANO: Balapan Terakhir — Benchmark 30 Frame (1080x1920, 30 FPS)
Untuk Google Colab / Kaggle GPU (Cycles OPTIX/CUDA) maupun perbandingan EEVEE Next.

Cara pakai di Colab/Kaggle:
  !pip install -q "bpy==4.5.*" pillow numpy
  !python3 benchmark_cycles_gpu_30frames.py --blend nano_balapan_terakhir_v3.blend --engine CYCLES --samples 48
"""

import argparse
import json
import math
import os
import time
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw


def configure_device(scene, engine, samples):
    if engine == "EEVEE":
        scene.render.engine = "BLENDER_EEVEE_NEXT"
        scene.eevee.taa_render_samples = samples
        return "EEVEE_NEXT"

    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3

    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "HIP"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == backend]
            if gpus:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                scene.cycles.device = "GPU"
                return f"GPU:{backend} ({', '.join(d.name for d in gpus)})"
        except Exception:
            continue

    scene.cycles.device = "CPU"
    return "CPU"


def ensure_fog(world, density):
    wt = world.node_tree
    out = next((n for n in wt.nodes if n.type == "OUTPUT_WORLD"), None)
    if not out:
        return
    vol = wt.nodes.get("BenchVol")
    if density <= 0.0:
        if vol:
            wt.nodes.remove(vol)
        return
    if not vol:
        vol = wt.nodes.new("ShaderNodeVolumeScatter")
        vol.name = "BenchVol"
        vol.inputs["Color"].default_value = (0.72, 0.78, 0.90, 1.0)
        vol.inputs["Anisotropy"].default_value = 0.55
        wt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    vol.inputs["Density"].default_value = density


def set_sky(world, horizon, zenith, strength):
    wt = world.node_tree
    cr = next((n for n in wt.nodes if n.type == "VALTORGB"), None)
    bg = next((n for n in wt.nodes if n.type == "BACKGROUND"), None)
    if cr:
        cr.color_ramp.elements[0].color = (*horizon, 1.0)
        cr.color_ramp.elements[1].color = (*zenith, 1.0)
    if bg:
        bg.inputs["Strength"].default_value = strength


def aim_camera(cam, loc, target, lens=35, fstop=3.2):
    cam.location = loc
    cam.data.lens = lens
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = direction.length
    cam.data.dof.aperture_fstop = fstop


def build_30_benchmarks():
    # 5 kategori x 6 frame bergerak = 30 frame
    shots = []
    # 1. Malam — Jembatan Pelangi (6 frame pan/push-in)
    for i in range(6):
        t = i / 5.0
        shots.append((
            f"01_malam_{i+1:02d}", "malam",
            (0.0 + t * 1.6, 14.5 - t * 3.0, 5.2 - t * 1.2),
            (0.0, -2.5, 1.8), 26,
            (0.06, 0.07, 0.16), (0.015, 0.02, 0.06), 0.55, 0.0, 250, 1100, 0.0
        ))
    # 2. Malam — Sirene Polisi & Pantulan (6 frame tracking)
    for i in range(6):
        t = i / 5.0
        shots.append((
            f"02_sirene_{i+1:02d}", "sirene",
            (-2.6 + t * 1.2, -3.8 - t * 1.5, 1.45),
            (0.85, -8.8, 1.05), 38,
            (0.05, 0.06, 0.14), (0.015, 0.02, 0.05), 0.40, 0.0, 2600, 550, 0.0
        ))
    # 3. Kabut Volumetrik Malam (6 frame dolly)
    for i in range(6):
        t = i / 5.0
        shots.append((
            f"03_kabut_{i+1:02d}", "kabut",
            (0.2 - t * 1.0, 6.0 - t * 2.2, 2.0),
            (0.0, -6.5, 1.05), 30,
            (0.06, 0.08, 0.16), (0.02, 0.03, 0.06), 0.48, 0.018, 2200, 650, 0.0
        ))
    # 4. Pagi / Fajar Alun-Alun (6 frame crane)
    for i in range(6):
        t = i / 5.0
        shots.append((
            f"04_pagi_{i+1:02d}", "pagi",
            (0.4 + t * 1.5, 6.2 - t * 1.4, 1.65 + t * 0.8),
            (-1.6, 0.6, 1.15), 34,
            (1.0, 0.68, 0.42), (0.26, 0.46, 0.78), 0.95, 0.0, 0, 1400, 3.2
        ))
    # 5. Pergerakan Kamera Cepat + Motion Blur (6 frame side whip/tracking)
    for i in range(6):
        t = i / 5.0
        shots.append((
            f"05_motion_{i+1:02d}", "motion",
            (-5.2 + t * 2.8, -3.6 + t * 2.4, 1.10),
            (0.0, -1.5 + t * 0.8, 0.80), 32,
            (0.05, 0.06, 0.14), (0.015, 0.02, 0.05), 0.45, 0.008, 600, 1000, 0.0
        ))
    return shots


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blend", default="nano_balapan_terakhir_v3.blend")
    parser.add_argument("--engine", choices=["CYCLES", "EEVEE"], default="CYCLES")
    parser.add_argument("--samples", type=int, default=48)
    parser.add_argument("--out", default="bench_out")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=args.blend)
    scene = bpy.context.scene
    device_label = configure_device(scene, args.engine, args.samples)

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.5
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"

    world = scene.world
    cam = scene.camera
    l_key = bpy.data.objects.get("Key")
    l_red = bpy.data.objects.get("SirenR")
    l_blu = bpy.data.objects.get("SirenB")
    l_sun = bpy.data.objects.get("Sun")

    shots = build_30_benchmarks()
    results = []
    out_files = []

    for label, cat, loc, tgt, lens, hcol, zcol, sstr, fog, sir, key, sun_e in shots:
        set_sky(world, hcol, zcol, sstr)
        ensure_fog(world, fog)
        if l_red: l_red.data.energy = sir
        if l_blu: l_blu.data.energy = sir
        if l_key: l_key.data.energy = key
        if l_sun: l_sun.data.energy = sun_e
        aim_camera(cam, loc, tgt, lens=lens)

        fp = os.path.join(args.out, f"{label}.png")
        scene.render.filepath = fp
        t0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        dt = time.perf_counter() - t0
        results.append({"frame": label, "category": cat, "seconds": round(dt, 2)})
        out_files.append((label, fp))
        print(f"[{len(results):02d}/30] {label}: {dt:.2f}s")

    secs = [r["seconds"] for r in results]
    avg_s = sum(secs) / len(secs)
    by_cat = {}
    for cat in ("malam", "sirene", "kabut", "pagi", "motion"):
        vals = [r["seconds"] for r in results if r["category"] == cat]
        by_cat[cat] = round(sum(vals) / len(vals), 2)

    report = {
        "engine": args.engine,
        "device": device_label,
        "samples": args.samples,
        "resolution": "1080x1920",
        "fps": 30,
        "total_benchmark_frames": len(results),
        "total_benchmark_seconds": round(sum(secs), 2),
        "avg_seconds_per_frame": round(avg_s, 2),
        "min_seconds": round(min(secs), 2),
        "max_seconds": round(max(secs), 2),
        "avg_by_category": by_cat,
        "projected_hours_4950_frames": round((avg_s * 4950) / 3600.0, 2),
        "frames": results,
    }
    with open(os.path.join(args.out, "benchmark_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    # 6x5 contact sheet
    tw, th = 216, 384
    grid = Image.new("RGB", (tw * 6, th * 5), (14, 16, 22))
    draw = ImageDraw.Draw(grid)
    for idx, (label, fp) in enumerate(out_files):
        im = Image.open(fp).convert("RGB").resize((tw, th), Image.LANCZOS)
        gx, gy = (idx % 6) * tw, (idx // 6) * th
        grid.paste(im, (gx, gy))
        draw.rectangle([gx, gy, gx + tw, gy + 22], fill=(0, 0, 0))
        draw.text((gx + 5, gy + 5), f"{label} ({results[idx]['seconds']}s)", fill=(255, 225, 90))
    grid.save(os.path.join(args.out, "qa_benchmark_30frames.jpg"), quality=90)
    print(json.dumps({k: report[k] for k in ("device", "avg_seconds_per_frame", "avg_by_category", "projected_hours_4950_frames")}, indent=2))


if __name__ == "__main__":
    main()
