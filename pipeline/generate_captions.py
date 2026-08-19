"""
Step 2: 음성(mp3) -> 자막(srt)

faster-whisper로 방금 생성한 음성을 다시 분석해서, 실제 발화 타이밍에
정확히 맞는 SRT 자막을 만듭니다. (Vrew의 자동 자막 생성 기능을 대체)

내 목소리가 아니라 AI가 만든 음성이므로 발음이 아주 명확해서
Whisper 인식 정확도가 매우 높게 나옵니다.
"""

import os
from faster_whisper import WhisperModel

# 모델 크기: tiny/base/small/medium/large-v3
# 노트북 CPU 기준으로는 "small"이 속도/정확도 균형이 좋습니다.
MODEL_SIZE = "small"


def format_timestamp(seconds: float) -> str:
    """SRT 형식 타임스탬프로 변환 (00:00:01,234)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def generate_captions(audio_path: str, output_srt_path: str) -> str:
    """
    음성 파일을 분석해 SRT 자막 파일을 생성한다.

    Args:
        audio_path: 분석할 mp3 파일 경로
        output_srt_path: 저장할 srt 파일 경로

    Returns:
        저장된 srt 파일 경로
    """
    model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")

    segments, _info = model.transcribe(
        audio_path,
        language="ko",
        word_timestamps=False,
        vad_filter=True,  # 무음 구간 자동 제거로 자막 밀림 방지
    )

    os.makedirs(os.path.dirname(output_srt_path), exist_ok=True)

    with open(output_srt_path, "w", encoding="utf-8") as srt_file:
        for idx, segment in enumerate(segments, start=1):
            start = format_timestamp(segment.start)
            end = format_timestamp(segment.end)
            text = segment.text.strip()
            srt_file.write(f"{idx}\n{start} --> {end}\n{text}\n\n")

    print(f"[generate_captions] 자막 파일 생성 완료: {output_srt_path}")
    return output_srt_path


if __name__ == "__main__":
    generate_captions("../output/test_audio.mp3", "../output/test_captions.srt")
