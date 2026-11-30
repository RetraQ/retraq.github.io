"""Render tools/method_video/film.html into static/videos/method.mp4 and its poster.

Setup (once, from the repository root):
    npm i katex@0.18.9
    pip install playwright && python -m playwright install chromium
Needs ffmpeg on the PATH. Then run from anywhere:
    python tools/method_video/render.py            # all scenes, then join
    python tools/method_video/render.py 4 8        # re-render scenes 4 and 8 only, then join

Every scene is its own H.264 file in tools/method_video/scenes/; frames are piped straight into ffmpeg.
Edit scene text, timing and drawing in film.html (array SC). Set CHROME=/path/to/chrome to use a system Chrome.
"""
import asyncio, os, subprocess, sys, time
from pathlib import Path
from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCENES = HERE / "scenes"
FPS = 30
ENC = ["-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]


async def render(which):
    SCENES.mkdir(exist_ok=True)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {}
        browser = await p.chromium.launch(**kw)
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        await page.goto((HERE / "film.html").as_uri())
        await page.evaluate("window.ready")
        n = await page.evaluate("SC.length")
        # scenes never rendered on this machine are always rendered, so the joined video is complete
        missing = [i for i in range(n) if not (SCENES / f"s{i:02d}.mp4").exists()]
        which = sorted(set(which) | set(missing)) if which else list(range(n))
        for i in which:
            t0 = time.time()
            dur = await page.evaluate(f"setScene({i})")
            await page.evaluate("document.fonts.ready")
            await page.wait_for_timeout(200)
            frames = round(dur * FPS)
            tmp, final = SCENES / f"s{i:02d}.tmp.mp4", SCENES / f"s{i:02d}.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg",
                                   "-framerate", str(FPS), "-i", "-", *ENC, str(tmp)], stdin=subprocess.PIPE)
            for f in range(frames):
                await page.evaluate(f"seek({f / FPS})")
                ff.stdin.write(await page.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            if ff.wait() != 0:
                sys.exit(f"ffmpeg failed on scene {i}")
            os.replace(tmp, final)  # only a finished render replaces the old file
            print(f"scene {i}: {frames} frames, {time.time() - t0:.0f}s", flush=True)
        # poster: the three-step RetraQ scene, fully drawn
        await page.evaluate("setScene(8)")
        await page.evaluate("document.fonts.ready")
        await page.wait_for_timeout(200)
        await page.evaluate("seek(10.9)")
        await page.screenshot(path=str(ROOT / "static/images/poster_method.jpg"), type="jpeg", quality=88)
        await browser.close()
    files = sorted(SCENES.glob("s[0-9][0-9].mp4"))
    (SCENES / "list.txt").write_text("".join(f"file '{f.name}'\n" for f in files))
    out = ROOT / "static/videos/method.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(SCENES / "list.txt"),
                    "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(f"wrote {out} from {len(files)} scenes")


if __name__ == "__main__":
    asyncio.run(render([int(a) for a in sys.argv[1:]]))
