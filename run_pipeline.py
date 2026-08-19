"""
전체 파이프라인 실행: 대본(txt) -> 음성(mp3) -> 자막(srt) -> 완성 영상(mp4)

사용법:
    python run_pipeline.py sample_script.txt

대본 파일 하나만 넣으면 output/ 폴더에 오늘 날짜로 된 완성 영상이 나옵니다.
"""

import sys
import os
from datetime import date

from pipeline.generate_audio import generate_audio
from pipeline.generate_captions import generate_captions
from pipeline.render_video import render_video


def run(script_path: str) -> None:
    if not os.path.exists(script_path):
        print(f"대본 파일을 찾을 수 없습니다: {script_path}")
        sys.exit(1)

    with open(script_path, "r", encoding="utf-8") as f:
        script_text = f.read().strip()

    today = date.today().isoformat()
    out_dir = os.path.join("output", today)
    os.makedirs(out_dir, exist_ok=True)

    audio_path = os.path.join(out_dir, "narration.mp3")
    srt_path = os.path.join(out_dir, "captions.srt")
    video_path = os.path.join(out_dir, f"econ-news-{today}.mp4")

    print("=== 1/3 음성 생성 중 ===")
    generate_audio(script_text, audio_path)

    print("=== 2/3 자막 생성 중 ===")
    generate_captions(audio_path, srt_path)

    print("=== 3/3 영상 합성 중 ===")
    render_video(audio_path, srt_path, video_path)

    print(f"\n완료! 결과물: {video_path}")
    print("이제 이 mp4를 그대로 릴스/쇼츠에 업로드하면 됩니다.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("사용법: python run_pipeline.py <대본파일.txt>")
        sys.exit(1)
    run(sys.argv[1])
