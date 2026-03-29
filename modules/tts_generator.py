"""
tts_generator.py
edge-tts로 한국어 나레이션 생성 (Microsoft 서버, 완전 무료)
pip install edge-tts
"""
import asyncio
import os
import edge_tts
from config import TTS_VOICE


async def _synthesize(text, output_path, voice):
    await edge_tts.Communicate(text, voice).save(output_path)


def generate_tts(text, output_path, voice=None):
    """텍스트 → MP3 음성 파일 생성 (완전 무료)"""
    voice = voice or TTS_VOICE
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    asyncio.run(_synthesize(text, output_path, voice))
    return output_path


def generate_all_tts(scene_data, output_dir):
    """씬 데이터의 전체 컷 나레이션 생성"""
    os.makedirs(output_dir, exist_ok=True)
    results = []
    for cut in scene_data["cuts"]:
        cid = cut["cut_id"]
        narration = cut["narration"]
        audio_path = os.path.join(output_dir, f"cut_{cid:02d}.mp3")
        print(f"🎙️  컷 {cid} TTS: \"{narration[:30]}...\"")
        generate_tts(narration, audio_path)
        results.append({"cut_id": cid, "audio_path": audio_path,
                        "narration": narration, "duration_sec": cut.get("duration_sec", 4)})
    print(f"✅ TTS 완료: {len(results)}개")
    return results
