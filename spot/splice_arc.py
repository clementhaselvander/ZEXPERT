"""Remplace les images 493 → 618 du spot par le plan recomposé (son d'origine conservé).
Usage : python3 splice_arc.py spot.mp4 plan.mp4 sortie.mp4"""
import subprocess, sys
import cv2
SRC, CLIP, OUT = sys.argv[1:4]
W, H, FPS, K0, K1 = 1920, 1080, 30, 493, 618
dec, clip = cv2.VideoCapture(SRC), cv2.VideoCapture(CLIP)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-i", SRC, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                        "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy",
                        "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
n = 0
while True:
    ok, im = dec.read()
    if not ok: break
    if K0 <= n <= K1:
        im = clip.read()[1]
    enc.stdin.write(im.tobytes()); n += 1
enc.stdin.close(); enc.wait(); print("images :", n)
