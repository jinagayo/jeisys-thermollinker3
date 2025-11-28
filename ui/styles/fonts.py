import matplotlib.font_manager as fm  # 폰트 관리자
import matplotlib.pyplot as plt  # 그래프 그리기
from pathlib import Path  # 파일 경로 관리

def fonts(fallback_font="Malgun Gothic"):
 
    BASE_DIR = Path(__file__).resolve().parent   # fonts.py가 있는 ui/styles 폴더 
    font_path = BASE_DIR/"NotoSansKR-Bold.ttf"

    if not font_path.is_file():
        # 파일이 없으면 그냥 fallback 폰트로 설정
        print(f"Noto Sans KR 폰트 파일을 찾을 수 없습니다. fallback 폰트: {fallback_font} 사용")
        plt.rcParams['font.family'] = fallback_font
        plt.rcParams['axes.unicode_minus'] = False
        return fallback_font

    
    # 1) Matplotlib에 폰트 파일 등록
    fm.fontManager.addfont(str(font_path))

    # 2) 이 폰트의 이름 가져오기
    prop = fm.FontProperties(fname=str(font_path))
    font_name = prop.get_name()

    # 3) rcParams 에 반영
    plt.rcParams['font.family'] = font_name
    plt.rcParams['font.sans-serif'] = [font_name, fallback_font]
    plt.rcParams['font.weight'] = 'bold'
    plt.rcParams['axes.labelweight'] = 'bold'
    plt.rcParams['axes.titleweight'] = 'bold'
    plt.rcParams['xtick.major.width'] = 1.2
    plt.rcParams['ytick.major.width'] = 1.2
    plt.rcParams['axes.unicode_minus'] = False

    return font_name
