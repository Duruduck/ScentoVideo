"""
main.py
웹소설 → 숏폼 영상 파이프라인 실행 진입점

실행 방법:
  python main.py                  # 대화형 모드 (단계 선택 가능)
  python main.py --full           # 전체 자동 실행
  python main.py --step analyze   # 씬 분석만
  python main.py --step images    # 이미지 생성만 (scenes/ JSON 필요)
  python main.py --step tts       # TTS만
  python main.py --step assemble  # 영상 조합만
"""
import os
import sys
import json
import argparse
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from modules.scene_analyzer import analyze_scene, save_scene_data
from modules.image_generator import generate_all_images
from modules.tts_generator import generate_all_tts
from modules.assembler import assemble_slideshow
from config import OUTPUT_DIR


# ─── 캐릭터 카드 예시 ────────────────────────────────────────
# 실제 사용 시 이 부분을 자신의 소설 캐릭터로 교체하세요

EXAMPLE_CHARACTERS = [
    {
        "name": "이제온",
        "description": "냉혹한 황제. 은발에 얼음처럼 차가운 눈빛을 가진 절대 권력자.",
        "appearance": (
            "silver long hair, ice blue eyes, sharp jawline, tall muscular male, "
            "black emperor robe with gold trim, cold expressionless face, "
            "pale skin, imperial crown"
        ),
    },
    {
        "name": "서하린",
        "description": "황후. 겉으론 온순하지만 내면에 강인한 의지를 품은 여성.",
        "appearance": (
            "long black hair with loose waves, dark brown eyes, elegant female, "
            "white and gold hanbok-style dress, gentle smile, soft features, "
            "small silver hairpin"
        ),
    },
]

EXAMPLE_SCENE = """
황제 이제온은 차가운 시선으로 무릎 꿇은 신하들을 내려다보았다.
"감히 황후를 모욕했다고?"
낮고 조용한 목소리였지만, 그 안에 담긴 분노는 온 궁궐을 얼어붙게 했다.
서하린은 그의 옆에서 눈을 내리깔고 있었다.
'제발, 그냥 넘어가 주세요...'
하지만 황제는 이미 손을 들어올렸다.
황금빛 용 문양의 소맷자락이 스치며, 신하들 앞에 차가운 선언이 떨어졌다.
"오늘부로 삼족을 멸한다."
"""


def step_analyze(session_dir, characters, scene, style, num_cuts):
    print("\n" + "="*50)
    print("📖 1단계: 씬 분석")
    print("="*50)
    scene_data = analyze_scene(characters=characters, scene_description=scene, style=style, num_cuts=num_cuts)
    scene_path = os.path.join(session_dir, "scenes", "scene_data.json")
    os.makedirs(os.path.dirname(scene_path), exist_ok=True)
    save_scene_data(scene_data, scene_path)
    print("\n컷 목록:")
    for cut in scene_data["cuts"]:
        print(f"  [{cut['cut_id']}] {cut['duration_sec']}초 | {cut['camera']} | {cut['narration'][:30]}...")
    return scene_data


def step_images(session_dir, scene_data):
    print("\n" + "="*50)
    print("🎨 2단계: 이미지 생성")
    print("="*50)
    return generate_all_images(scene_data, os.path.join(session_dir, "images"))


def step_tts(session_dir, scene_data):
    print("\n" + "="*50)
    print("🎙️  3단계: TTS 나레이션 생성")
    print("="*50)
    return generate_all_tts(scene_data, os.path.join(session_dir, "audio"))


def step_assemble(session_dir, scene_data, image_paths, tts_results):
    print("\n" + "="*50)
    print("🎬 4단계: 영상 조합")
    print("="*50)
    title_safe = scene_data["title"].replace(" ", "_").replace("/", "-")
    output_path = os.path.join(session_dir, "final", f"{title_safe}.mp4")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    return assemble_slideshow(image_paths, tts_results, output_path)


def interactive_mode():
    print("\n" + "="*60)
    print("🎬 웹소설 → 숏폼 영상 생성기")
    print("="*60)

    print("\n캐릭터 설정:")
    print("  1) 예시 캐릭터 사용 (이제온 + 서하린)")
    print("  2) 직접 입력")
    char_choice = input("선택 (1/2): ").strip()

    if char_choice == "2":
        characters = []
        n = int(input("캐릭터 수: "))
        for i in range(n):
            print(f"\n캐릭터 {i+1}")
            name = input("  이름: ").strip()
            description = input("  한국어 설명: ").strip()
            appearance = input("  영문 외형 프롬프트: ").strip()
            characters.append({"name": name, "description": description, "appearance": appearance})
    else:
        characters = EXAMPLE_CHARACTERS
        print("  → 예시 캐릭터 사용")

    print("\n장면 묘사:")
    print("  1) 예시 장면 사용")
    print("  2) 직접 입력")
    scene_choice = input("선택 (1/2): ").strip()

    if scene_choice == "2":
        print("장면 묘사 입력 (빈 줄 + Enter로 완료):")
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        scene = "\n".join(lines)
    else:
        scene = EXAMPLE_SCENE
        print("  → 예시 장면 사용")

    style_map = {"1": "anime", "2": "webtoon", "3": "realistic"}
    print("\n스타일: 1) anime  2) webtoon  3) realistic")
    style = style_map.get(input("선택 (기본=1): ").strip(), "anime")

    num_cuts = input("컷 수 (4~8, 기본=6): ").strip()
    num_cuts = int(num_cuts) if num_cuts.isdigit() else 6

    print("\n실행 단계:")
    print("  1) 전체 자동  2) 씬 분석만  3) 분석+이미지  4) 분석+이미지+TTS")
    step_choice = input("선택 (기본=2): ").strip() or "2"

    session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_dir = os.path.join(OUTPUT_DIR, session_id)
    os.makedirs(session_dir, exist_ok=True)
    print(f"\n📁 세션 폴더: {session_dir}")

    scene_data = step_analyze(session_dir, characters, scene, style, num_cuts)

    if step_choice == "1":
        input("\n▶ Enter를 누르면 이미지 생성을 시작합니다...")
        image_paths = step_images(session_dir, scene_data)
        tts_results = step_tts(session_dir, scene_data)
        final = step_assemble(session_dir, scene_data, image_paths, tts_results)
        print(f"\n🎉 완성! → {final}")
    elif step_choice == "2":
        print(f"\n✅ 씬 분석 완료: {session_dir}/scenes/scene_data.json")
        print("   다음 단계: python main.py --session", session_id)
    elif step_choice == "3":
        input("\n▶ Enter를 누르면 이미지 생성을 시작합니다...")
        step_images(session_dir, scene_data)
    elif step_choice == "4":
        input("\n▶ Enter를 누르면 이미지+TTS 생성을 시작합니다...")
        step_images(session_dir, scene_data)
        step_tts(session_dir, scene_data)
        print(f"\n✅ 완료. 영상 조합: python main.py --session {session_id} --step assemble")


def cli_mode(args):
    if args.full:
        session_dir = os.path.join(OUTPUT_DIR, datetime.now().strftime("%Y%m%d_%H%M%S"))
        os.makedirs(session_dir, exist_ok=True)
        scene_data = step_analyze(session_dir, EXAMPLE_CHARACTERS, EXAMPLE_SCENE, "anime", 6)
        image_paths = step_images(session_dir, scene_data)
        tts_results = step_tts(session_dir, scene_data)
        final = step_assemble(session_dir, scene_data, image_paths, tts_results)
        print(f"\n🎉 완성! → {final}")
        return

    if args.session:
        session_dir = os.path.join(OUTPUT_DIR, args.session)
        with open(os.path.join(session_dir, "scenes", "scene_data.json"), "r", encoding="utf-8") as f:
            scene_data = json.load(f)
        if args.step == "images":
            step_images(session_dir, scene_data)
        elif args.step == "tts":
            step_tts(session_dir, scene_data)
        elif args.step == "assemble":
            image_paths = sorted([os.path.join(session_dir, "images", f)
                for f in os.listdir(os.path.join(session_dir, "images")) if f.endswith(".png")])
            tts_results = generate_all_tts(scene_data, os.path.join(session_dir, "audio"))
            step_assemble(session_dir, scene_data, image_paths, tts_results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="웹소설 → 숏폼 영상 생성기")
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--session", type=str)
    parser.add_argument("--step", type=str, choices=["analyze", "images", "tts", "assemble"])
    args = parser.parse_args()
    if args.full or args.session:
        cli_mode(args)
    else:
        interactive_mode()
