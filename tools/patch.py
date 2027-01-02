# вклейка перерисованных кусков: patch.py build/ID  (куски p_<сек>.mp4) -> video-fixed.mp4
import sys, glob, re, subprocess
cnt = lambda f: int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
d = sys.argv[1]; P = sorted((round(float(re.search(r"p_([\d.]+)\.mp4", f)[1]) * 30), f) for f in glob.glob(d + "/p_*.mp4"))
K = len(P); fc = [f"[0:v]split={K + 1}" + "".join(f"[s{i}]" for i in range(K + 1))]; at = 0; seq = ""
for i, (f0, f) in enumerate(P):
    fc += [f"[s{i}]trim=start_frame={at}:end_frame={f0},setpts=PTS-STARTPTS[a{i}]", f"[{i + 1}:v]setpts=PTS-STARTPTS[b{i}]"]; seq += f"[a{i}][b{i}]"; at = f0 + cnt(f)
fc += [f"[s{K}]trim=start_frame={at},setpts=PTS-STARTPTS[z]", f"{seq}[z]concat=n={2 * K + 1}:v=1:a=0,fps=30[v]"]
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", d + "/video.mp4", *sum([["-i", f] for _, f in P], []), "-filter_complex", ";".join(fc), "-map", "[v]", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", d + "/video-fixed.mp4"], check=True)
print("кадров было/стало", cnt(d + "/video.mp4"), cnt(d + "/video-fixed.mp4"))
