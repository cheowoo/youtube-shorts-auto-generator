"""
Step 1: 대본(txt) -> AI 음성(mp3)

Google Cloud Text-to-Speech를 사용해 대본을 한국어 나레이션으로 변환합니다.
Vrew의 "텍스트로 비디오 만들기" 중 음성 생성 부분을 API로 대체하는 역할입니다.
"""

import os
import truststore

# Use the Windows OS trust store for TLS verification instead of certifi's
# bundle, so certs injected by local antivirus/proxy TLS interception
# (e.g. Avast) are trusted the same way the OS already trusts them.
truststore.inject_into_ssl()

from google.cloud import texttospeech
from dotenv import load_dotenv

load_dotenv()

VOICE_NAME = os.getenv("TTS_VOICE_NAME", "ko-KR-Neural2-C")
LANGUAGE_CODE = os.getenv("TTS_LANGUAGE_CODE", "ko-KR")


def generate_audio(script_text: str, output_path: str) -> str:
    """
    대본 텍스트를 mp3 음성 파일로 변환한다.

    Args:
        script_text: 나레이션할 전체 대본 (경제뉴스 스크립트)
        output_path: 저장할 mp3 파일 경로

    Returns:
        저장된 mp3 파일 경로
    """
    # rest transport avoids grpc's separate cert store, which fails behind
    # antivirus/proxy TLS interception (e.g. Avast) even when the OS trusts it.
    client = texttospeech.TextToSpeechClient(transport="rest")

    synthesis_input = texttospeech.SynthesisInput(text=script_text)

    voice = texttospeech.VoiceSelectionParams(
        language_code=LANGUAGE_CODE,
        name=VOICE_NAME,
    )

    # speaking_rate: 1.0이 기본 속도. 경제뉴스 톤은 살짝 또박또박하게 0.98~1.02 권장
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3,
        speaking_rate=1.0,
        pitch=0.0,
    )

    response = client.synthesize_speech(
        input=synthesis_input, voice=voice, audio_config=audio_config
    )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "wb") as out:
        out.write(response.audio_content)

    print(f"[generate_audio] 음성 파일 생성 완료: {output_path}")
    return output_path


if __name__ == "__main__":
    # 단독 테스트용
    sample = "안녕하세요, 오늘의 경제뉴스입니다. 코스피가 2.3퍼센트 상승 마감했습니다."
    generate_audio(sample, "../output/test_audio.mp3")
