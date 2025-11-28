from ui.styles.fonts import fonts
from ui.views.main_window import MainWindow

# 함수 호출로 폰트 설정
APP_FONT_FAMILY = fonts()
print(f"사용된 폰트: {APP_FONT_FAMILY}")

# main 함수 : 프로그램 진입점
def main():
    app = MainWindow(APP_FONT_FAMILY)
    app.mainloop()

# __name__ : 현재 모듈 이름 저장 -> 직접 실행되었을 때만 main() 함수 호출
if __name__ == "__main__":
    main()
