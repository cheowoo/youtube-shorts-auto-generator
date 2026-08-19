"""
Step 3: 배경영상 + 음성 + 자막 -> 완성된 세로형 mp4

ffmpeg를 직접 호출해서 CapCut 없이도 바로 업로드 가능한 결과물을 만듭니다.
자막은 SRT를 그대로 영상에 번인(burn-in)합니다.

사전 준비물 (assets 폴더에 넣어두세요):
- assets/backgrounds/ 안에 세로형(9:16) 배경 영상 mp4 여러 개
  (Pexels/Pixabay에서 "stock market", "city night" 등으로 받은 무료 클립)
- assets/intro/intro.mp4  (3초짜리 고정 인트로, 선택 사항)
"""

import os
import random
import subprocess

VIDEO_WIDTH = int(os.getenv("VIDEO_WIDTH", 1080))
VIDEO_HEIGHT = int(os.getenv("VIDEO_HEIGHT", 1920))

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")
BACKGROUNDS_DIR = os.path.join(ASSETS_DIR, "backgrounds")
INTRO_PATH = os.path.join(ASSETS_DIR, "intro", "intro.mp4")


def _pick_background() -> str:
    candidates = [
        os.path.join(BACKGROUNDS_DIR, f)
        for f in os.listdir(BACKGROUNDS_DIR)
        if f.lower().endswith((".mp4", ".mov"))
    ]
    if not candidates:
        raise FileNotFoundError(
            f"{BACKGROUNDS_DIR} 에 배경 영상이 없습니다. "
            "Pexels/Pixabay에서 세로형 무료 영상을 받아 넣어주세요."
        )
    return random.choice(candidates)


def _escape_for_subtitles_filter(path: str) -> str:
    """ffmpeg의 subtitles 필터는 ':'를 옵션 구분자로 쓰므로
    Windows 절대경로의 드라이브 콜론을 '\\:'로 이스케이프해야 한다."""
    path = os.path.abspath(path).replace("\\", "/")
    return path.replace(":", "\\\\:")


def _get_audio_duration(audio_path: str) -> float:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", audio_path,
        ],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def render_video(audio_path: str, srt_path: str, output_path: str,
                  background_path: str | None = None,
                  use_intro: bool = True) -> str:
    """
    배경 영상 + 음성 + 자막을 합쳐 최종 mp4를 만든다.

    Args:
        audio_path: TTS로 만든 mp3 경로
        srt_path: 자막 srt 경로
        output_path: 결과물 mp4 저장 경로
        background_path: 배경 영상 경로 (없으면 assets/backgrounds에서 랜덤 선택)
        use_intro: assets/intro/intro.mp4가 있으면 앞에 붙일지 여부

    Returns:
        저장된 mp4 경로
    """
    background_path = background_path or _pick_background()
    duration = _get_audio_duration(audio_path)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    main_clip_path = output_path.replace(".mp4", "_main.mp4")

    # 배경 영상을 음성 길이에 맞게 자르고, 세로형 비율로 크롭/스케일 후
    # 자막을 번인하고 음성을 입힌다.
    # subtitles 필터의 자막 스타일(폰트 크기/색상/외곽선)은 필요에 맞게 조정하세요.
    vf = (
        f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={VIDEO_WIDTH}:{VIDEO_HEIGHT},"
        f"subtitles=filename={_escape_for_subtitles_filter(srt_path)}:force_style="
        "'FontName=Noto Sans KR,FontSize=20,PrimaryColour=&HFFFFFF,"
        "OutlineColour=&H000000,BorderStyle=1,Outline=2,Alignment=2,MarginV=120'"
    )

    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1", "-i", background_path,
        "-i", audio_path,
        "-t", str(duration),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        main_clip_path,
    ]
    subprocess.run(cmd, check=True)

    if use_intro and os.path.exists(INTRO_PATH):
        _concat_intro(INTRO_PATH, main_clip_path, output_path)
        os.remove(main_clip_path)
    else:
        os.rename(main_clip_path, output_path)

    print(f"[render_video] 완성 영상 생성: {output_path}")
    return output_path


def _concat_intro(intro_path: str, main_path: str, output_path: str) -> None:
    """intro.mp4 + 본편을 이어붙인다 (해상도/코덱이 다르면 재인코딩)."""
    list_file = output_path.replace(".mp4", "_concat.txt")
    with open(list_file, "w") as f:
        f.write(f"file '{os.path.abspath(intro_path)}'\n")
        f.write(f"file '{os.path.abspath(main_path)}'\n")

    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file,
        "-c:v", "libx264", "-preset", "fast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k",
        output_path,
    ]
    subprocess.run(cmd, check=True)
    os.remove(list_file)
