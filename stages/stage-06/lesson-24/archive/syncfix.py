import subprocess
from pathlib import Path
base = Path("/workspace/ai-agents-2027/lesson24/scenes")
out = base / "syncfix"
out.mkdir(exist_ok=True)
enc = [
    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-r", "30",
    "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1",
    "-video_track_timescale", "15360", "-force_key_frames", "expr:eq(n,14)",
    "-bf", "0", "-color_range", "tv", "-colorspace", "bt709",
    "-color_primaries", "bt709", "-color_trc", "bt709", "-threads", "2",
    "-x264-params", "chromaloc=1",
]
jobs = [
    ("b05", "tpad=stop_mode=clone:stop_duration=1,trim=end_frame=2103,setpts=PTS-STARTPTS,setsar=1,format=yuv420p", 2103),
    ("b06a", "trim=start_frame=20,setpts=PTS-STARTPTS,setsar=1,format=yuv420p", 1151),
    ("b07", "tpad=stop_mode=clone:stop_duration=1,trim=end_frame=1467,setpts=PTS-STARTPTS,setsar=1,format=yuv420p", 1467),
    ("b08a", "trim=start_frame=8,setpts=PTS-STARTPTS,setsar=1,format=yuv420p", 1515),
    ("b08b", "tpad=stop_mode=clone:stop_duration=1,trim=end_frame=1008,setpts=PTS-STARTPTS,setsar=1,format=yuv420p", 1008),
    ("b09", "trim=start_frame=6,setpts=PTS-STARTPTS,setsar=1,format=yuv420p", 1376),
]
for bid, vf, frames in jobs:
    dst = out / f"{bid}.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(base / f"{bid}.mp4"), "-vf", vf, "-frames:v", str(frames), *enc, str(dst)])
    got = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(dst)], text=True).strip()
    print(bid, "want", frames, "got", got, flush=True)
