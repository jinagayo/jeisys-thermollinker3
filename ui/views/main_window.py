import tkinter as tk
from tkinter import ttk, filedialog, messagebox
#customtkinter : Tkinter를 현대적인 ui처럼 보이게 만들어주는 라이브러리
import customtkinter as ctk
from ui.views.sidebar import Sidebar
from ui.views.main_area import MainArea
from ui.plots.plot import Plot


class MainWindow(ctk.CTk, Plot):
    # 생성자 : 초기화 메서드
    def __init__(self, font_family: str ):
        super().__init__()    # 부모 클래스의 생성자 호출

        # 폰트 설정
        self.font_family = font_family
        self.heading_font = ctk.CTkFont(family=self.font_family, size=24, weight="bold")
        self.body_font = ctk.CTkFont(family=self.font_family, size=12)
        self.caption_font = ctk.CTkFont(family=self.font_family, size=11)
        self.section_title_font = ctk.CTkFont(family=self.font_family, size=15, weight="bold")

        # 창 제목 및 크기 설정
        self.title("ThermoLinker")
        self.geometry("1400x900")


        # 테마 설정
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("dark-blue")


        # 변수 초기화
        self.selected_mode = tk.StringVar(value="trend")
        self.chart_type = tk.StringVar(value="온도")
        # 범위 설정 변수 (StringVar로 변경하여 빈 문자열이나 부분 입력 허용)
        self.start_x = tk.StringVar(value="0.0")  # 원본 데이터 값 저장용
        self.end_x = tk.StringVar(value="100.0")  # 원본 데이터 값 저장용
        self.start_x_display = tk.StringVar(value="0.0")  # 표시용 (변환된 값)
        self.end_x_display = tk.StringVar(value="100.0")  # 표시용 (변환된 값)
        self.start_y = tk.StringVar(value="0.0")
        self.end_y = tk.StringVar(value="100.0")
        self.show_grid = tk.BooleanVar(value=True)
        self.excel_file = tk.StringVar(value="")
        self.excel_files = []  # distribution 모드에서 여러 파일 저장용
        self.mm_value_var = tk.DoubleVar(value=10.0)
        self.px_value_var = tk.DoubleVar(value=38.0)
        self.temp_vars = {}
        self._graph_update_timer = None
        
        # 그래프 설정 변수
        self.graph_title = tk.StringVar(value="")  # 빈 문자열이면 기본 제목 사용
        self.show_title = tk.BooleanVar(value=True)  # 제목 표시 여부
        self.show_legend = tk.BooleanVar(value=True)
        self.legend_location = tk.StringVar(value="best")
        self.legend_labels = {}  # 범례 이름 딕셔너리 {원본이름: 사용자정의이름}
        self.legend_colors = {}  # 범례 색상 딕셔너리 {원본이름: 색상코드}

        # UI 구성
        self.setup_ui()

    def setup_ui(self):
            # 메인 컨테이너
            self.grid_columnconfigure(1, weight=1)     # 1번 컬럼(main_area) 영역은 창의 크기에 따라 늘어나도록 설정
            self.grid_rowconfigure(0, weight=1)         # 0번 행은 창의 크기에 따라 높이가 늘어나도록 설정

            # 왼쪽 사이드바
            self.sidebar = Sidebar(self)
            self.sidebar.build()

            # 오른쪽 메인 영역
            self.main_area = MainArea(self)
            self.main_area.build()

    def create_section(self, parent, title):
        label = ctk.CTkLabel(
            parent,
            text=title,
            font=self.section_title_font,
            text_color="#334155",
        )
        label.pack(anchor="w", pady=(10, 5))

    
        



