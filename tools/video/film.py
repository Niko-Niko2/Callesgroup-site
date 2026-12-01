"""Films tools/video/build/video.html frame by frame and writes assets/video/intro.mp4 and intro-poster.jpg.
Needs: Python Playwright, Google Chrome, ffmpeg. Run gen.py and audio.py first.
  python3 tools/video/film.py            film every scene, join them, add the sound, make the poster
  python3 tools/video/film.py 3 5        film only scenes 3 and 5 again, then join
  python3 tools/video/film.py preview 3.6,27.5   save still frames to build/ to look at before filming"""
import sys, os, subprocess
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
B = HERE + "/build"; OUT = ROOT + "/assets/video"; FPS = 30
CUTS = [0, 7.2, 12.0, 19.2, 26.4, 31.2, 36.0, 40.8]     # scene starts, in seconds (same as T in gen.py)
POSTER_AT = 3.6
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
def run(*a): subprocess.run(a, check=True)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--force-color-profile=srgb", "--font-render-hinting=none"])
    pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    pg.goto("file://" + B + "/video.html"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
    def shot(t):
        pg.evaluate("seek(%.5f)" % t); return pg.screenshot(type="jpeg", quality=92)
    if sys.argv[1:2] == ["preview"]:
        for t in map(float, sys.argv[2].split(",")): open("%s/frame_%05.2f.jpg" % (B, t), "wb").write(shot(t))
        br.close(); sys.exit()
    for i in map(int, sys.argv[1:] or range(len(CUTS) - 1)):
        tmp, fin = "%s/sc%d.part.mp4" % (B, i), "%s/sc%d.mp4" % (B, i)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
        for n in range(round(CUTS[i] * FPS), round(CUTS[i + 1] * FPS)): ff.stdin.write(shot(n / FPS))
        ff.stdin.close()
        if ff.wait(): sys.exit("ffmpeg failed on scene %d" % i)
        os.replace(tmp, fin); print("scene", i, "done", flush=True)
    open(B + "/poster.jpg", "wb").write(shot(POSTER_AT)); br.close()
os.makedirs(OUT, exist_ok=True)
open(B + "/list.txt", "w").write("".join("file 'sc%d.mp4'\n" % i for i in range(len(CUTS) - 1)))
run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", B + "/list.txt", "-c", "copy", B + "/silent.mp4")
run("ffmpeg", "-y", "-loglevel", "error", "-i", B + "/silent.mp4", "-i", B + "/audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT + "/intro.mp4")
run("ffmpeg", "-y", "-loglevel", "error", "-i", B + "/poster.jpg", "-q:v", "5", OUT + "/intro-poster.jpg")
print("wrote", OUT + "/intro.mp4", os.path.getsize(OUT + "/intro.mp4"), "bytes")
