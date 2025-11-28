import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
from core.data_loader import DataLoader
from .sidebar_trend import Trend_Sidebar
from .sidebar_distribution_s import Distribution_Single_Sidebar
from .sidebar_distribution_m import Distribution_Multiple_Sidebar

class Sidebar():
    def __init__(self, controller):   #controller : MainWindow 객체를 참조하기 위한 매개변수 
        self.controller = controller
        self.dynamic_container = None   # 동적으로 생성된 컨테이너를 저장하기 위한 변수

    # 사이드바 구성 함수 
    def build(self):
        sidebar = ctk.CTkFrame(self.controller, width=320, corner_radius=0)   # MainWindow 객체에 속한 사이드바 프레임 생성
        sidebar.grid(row=0, column=0, sticky="nsew")    # 사이드바를 0번 행, 0번 컬럼에 배치하고, cell(0,0)에서 동서남북 모든 방향으로 꽉 채워줘
        sidebar.grid_propagate(False)    # 이 프레임 크기는 width=320 그대로 유지해.    Ex> label 이 하나라고 프레임이 줄어들면 안되니까

        # 사이드바 내부 구조
        # 스크롤 가능한 프레임 생성
        try:
            scroll_frame = ctk.CTkScrollableFrame(sidebar, width=320, label_text="")
            scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        except Exception:
            # CTlScrollableFrame 생성 실패시 일반 프레임 사용
            scroll_frame = ctk.CTkFrame(sidebar, width=300)
            scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self._build_header(scroll_frame)
        self._build_mode_section(scroll_frame, self.controller)
        self._build_excel_section(scroll_frame, self.controller)
        self._build_range_section(scroll_frame, self.controller)

        # trend_sidebar or distribution_sidebar 내용이 들어갈 공간
        self.dynamic_container = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        self.dynamic_container.pack(fill="both", expand=True)
        self.render_sidebar_by_mode()

        return sidebar
            

    def _build_header(self, parent):   # parent : 부모 컨테이너 (scroll_frame)
        header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0,20))   # pady : 상하 여백 20px   fill="x" : 가로 방향으로 꽉 채워줘

        title = ctk.CTkLabel(
        header_frame, 
        text="Chart Builder",
        font = self.controller.heading_font
        )
        title.pack(anchor="w")    # anchor="w" : 왼쪽 정렬

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Professional Data Visualization",
            font=self.controller.caption_font,
            text_color="gray"
        )
        subtitle.pack(anchor="w")

    def _build_mode_section(self, parent, controller):
        # 분석 모드 섹션 생성 - 레이블 생성
        self.controller.create_section(parent, "분석 모드 설정")
        # 모드 설정 프레임 생성
        mode_frame = ctk.CTkFrame(parent, fg_color="transparent")
        mode_frame.pack(fill="x", pady=(0,20))   # 위 아래 여백 20px   fill="x" : 가로 방향으로 꽉 채워줘

        # 모드 설정 옵션 리스트
        modes = [
            ("트랜드 분석 (시간-온도)", "trend"),
            ("온도 분포도 분석 (x축-온도) - 단일 파일", "distribution_single"),
            ("온도 분포도 분석 (x축-온도) - 다중 파일", "distribution_multiple"),
        ]

        for text, value in modes:
            radio = ctk.CTkRadioButton(
                mode_frame,
                text=text,
                font = self.controller.body_font,
                variable = self.controller.selected_mode,  # 모드 선택 변수
                value = value,
                fg_color="#2563eb",
                border_width_unchecked=2,   # 선택 안된 상태의 테두리 두께
                border_width_checked=4,   # 선택 된 상태의 테두리 두께
                radiobutton_width=16,   # 라디오 버튼 너비
                radiobutton_height=16,   # 라디오 버튼 높이
                hover_color="#93c5fd",
                command=self.render_sidebar_by_mode,   # 모드 선택 시 호출될 함수
            )
            radio.pack(anchor="w", pady=(0,10))   # 왼쪽 정렬   pady : 상하 여백 10px
    
    def _build_excel_section(self, parent, controller):
        self.controller.create_section(parent, "Excel 파일 설정")
        file_frame = ctk.CTkFrame(parent, fg_color="transparent")
        file_frame.pack(fill="x", pady=(0,20))   # 위 아래 여백 20px   fill="x" : 가로 방향으로 꽉 채워줘

        # 첫 번째 줄 : 파일 입력 필드와 파일 선택 버튼 담는 프레임 생성
        input_frame = ctk.CTkFrame(file_frame, fg_color="transparent")
        input_frame.pack(fill="x", pady=(0,5))

        file_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="파일을 선택하세요",
            textvariable=self.controller.excel_file,
            state="readonly"
        )
        file_entry.pack(side="left", fill="x", expand=True, padx=(0,5))

        browse_button = ctk.CTkButton(
            input_frame,
            text="파일 선택",
            width=80,
            font=self.controller.body_font,
            command = self.browse_file
        )
        browse_button.pack(side="right")

        # 두 번째 줄 : 데이터 로드 버튼 (전체 너비)
        load_button = ctk.CTkButton(
            file_frame,
            text="📊 데이터 로드",
            command=self.load_data,
            fg_color="#6495ED",  # cornflower blue 색상
            hover_color="#4169E1",  # 호버 시 조금 더 진한 색상
            text_color="white",
            font=self.controller.body_font,
            height=30, 
            border_width=0,
        )
        load_button.pack(fill="x")

    #범위 섹션
    def _build_range_section(self, parent, controller):
        self.controller.create_section(parent, "범위 설정")
        range_frame = ctk.CTkFrame(parent, fg_color="transparent")
        range_frame.pack(fill="x", pady=(0,20))
        range_frame.grid_columnconfigure(0, weight=1)
        range_frame.grid_columnconfigure(1, weight=1)

        # x축 범위 
        # x축 레이블 설정
        start_label = ctk.CTkLabel(
            range_frame,
            text="시작 x축",
            font = self.controller.body_font
        )
        start_label.grid(row=0, column=0, sticky="w", padx=(0,5), pady=(0,0))
        
        end_label = ctk.CTkLabel(
            range_frame,
            text="종료 x축",
            font = self.controller.body_font
        )
        end_label.grid(row=0, column=1, sticky="w", padx=(5,0), pady=(0,0))   # padx=(5,0), padx=(0,5) : 좌우 여백 5px

        # x축 범위 입력 필드
        # 중심이 0으로 설정이 체크되어 있으면 표시용 변수 사용, 아니면 원본 변수 사용
        center_to_zero = False
        if hasattr(self.controller, 'center_to_zero_var') and self.controller.center_to_zero_var.get():
            center_to_zero = True
        
        # 입력 필드 생성 (나중에 업데이트할 수 있도록 참조 저장)
        if center_to_zero:
            # 표시용 변수 사용 (변환된 값 표시)
            start_entry = ctk.CTkEntry(
                range_frame,
                textvariable=self.controller.start_x_display
            )
            end_entry = ctk.CTkEntry(
                range_frame,
                textvariable=self.controller.end_x_display
            )
        else:
            # 원본 변수 사용 (원본 데이터 값)
            start_entry = ctk.CTkEntry(
                range_frame,
                textvariable=self.controller.start_x
            )
            end_entry = ctk.CTkEntry(
                range_frame,
                textvariable=self.controller.end_x
            )
        
        # 입력 필드 참조를 controller에 저장 (체크박스 변경 시 업데이트용)
        self.controller.start_x_entry = start_entry
        self.controller.end_x_entry = end_entry
        
        start_entry.grid(row=1, column=0, sticky="ew", padx=(0,5), pady=(0,0))
        end_entry.grid(row=1, column=1, sticky="ew", padx=(5,0), pady=(0,0))

        # 업데이트 버튼
        x_update_button = ctk.CTkButton(
            range_frame,
            text="업데이트",
            font=self.controller.body_font,
            command=self._update_x_range,
            width=80,
        )
        x_update_button.grid(row=1, column=2, padx=(5,0))

        # y축 범위 
        # y축 레이블 설정
        y_start_label = ctk.CTkLabel(
            range_frame,
            text="시작 y축",
            font = self.controller.body_font
        )
        y_start_label.grid(row=2, column=0, sticky="w", padx=(0,5), pady=(0,0))

        y_end_label = ctk.CTkLabel(
            range_frame,
            text="종료 y축",
            font=self.controller.body_font
        )
        y_end_label.grid(row=2, column=1, sticky="w", padx=(5,0), pady=(0,0))

        # y축 범위 입력 필드
        y_start_entry = ctk.CTkEntry(
            range_frame,
            textvariable=self.controller.start_y
        )
        y_start_entry.grid(row=3, column=0, sticky="ew", padx=(0,5), pady=(0,0))

        y_end_entry = ctk.CTkEntry(
            range_frame,
            textvariable=self.controller.end_y
        )
        y_end_entry.grid(row=3, column=1, sticky="ew", padx=(5,0), pady=(0,0))

        # y축 업데이트 버튼
        y_update_button = ctk.CTkButton(
            range_frame,
            text="업데이트",
            font=self.controller.body_font,
            command=self._update_y_range,
            width=80,
        )
        y_update_button.grid(row=3, column=2, padx=(5,0))

    def render_sidebar_by_mode(self, *args):   # *args : 가변 인수, 여러 개의 인수를 받을 수 있음
        # 방어 코드
        if self.dynamic_container is None:
            return
        
        # 모드 변경 시 엑셀 파일 선택 관련 변수 초기화
        self.controller.excel_file.set("")
        self.controller.excel_files = []
        
        # dynamic_container 내용 초기화  (기존 위젯 싹 지움)
        # 새로운 사이드바 ui를 그리기 전에 초기화 하는 작업
        for child in self.dynamic_container.winfo_children():   # winfo_children() : dynamic_container 내부에 있는 모든 위젯을 반환
            child.destroy()

        # 선택된 모드에 따라 다른 사이드바 ui 생성
        mode = self.controller.selected_mode.get()
        if mode == "trend":
            # 트렌드 분석 모드일 때 Trend_Sidebar 사용
            trend_sidebar = Trend_Sidebar(self.controller)
            trend_sidebar.render_trend_content(self.dynamic_container)
        elif mode == "distribution_single" :
            # 분포 분석 모드일 때 Distribution_Sidebar 사용
            distribution_sidebar = Distribution_Single_Sidebar(self.controller)
            distribution_sidebar.render_distribution_single_content(self.dynamic_container)
            # 인스턴스를 controller에 저장 (데이터 로드 후 체크박스 갱신을 위해)
            self.controller.distribution_single_sidebar = distribution_sidebar
        elif mode == "distribution_multiple":
            # 다중 파일 분포 분석 모드일 때 Distribution_Multiple_Sidebar 사용
            distribution_multiple_sidebar = Distribution_Multiple_Sidebar(self.controller)
            distribution_multiple_sidebar.render_distribution_multiple_content(self.dynamic_container)
            # 인스턴스를 controller에 저장
            self.controller.distribution_multiple_sidebar = distribution_multiple_sidebar
            # 파일 선택 후 목록 업데이트를 위해 참조 저장
            self.controller.distribution_multiple_sidebar_instance = distribution_multiple_sidebar



    def browse_file(self):
        mode = self.controller.selected_mode.get()
        
        if mode == "distribution_multiple":
            # distribution_multiple 모드일 때 여러 파일 선택 가능
            filenames = filedialog.askopenfilenames(
                title = "Excel 파일 선택 (여러 개 선택 가능)",
                filetypes=[("Excel files", "*.xlsx *.xls"), ("All files","*.*")]
            )
            if filenames:
                # 기존 파일 목록에 새로 선택한 파일들 추가 (중복 제거)
                if not hasattr(self.controller, 'excel_files'):
                    self.controller.excel_files = []
                
                new_files = [f for f in filenames if f not in self.controller.excel_files]
                self.controller.excel_files.extend(new_files)
                
                # UI에 표시: 여러 파일 선택됨을 알림
                if len(self.controller.excel_files) == 1:
                    self.controller.excel_file.set(self.controller.excel_files[0])
                else:
                    self.controller.excel_file.set(f"{len(self.controller.excel_files)}개 파일 선택됨")
                
                # 파일 목록 UI 업데이트
                if hasattr(self.controller, 'distribution_multiple_sidebar_instance'):
                    self.controller.distribution_multiple_sidebar_instance._update_file_list()
        else:
            # trend 또는 distribution_single 모드일 때 단일 파일 선택
            filename = filedialog.askopenfilename(
                title = "Excel 파일 선택",
                filetypes=[("Excel files", "*.xlsx *.xls"), ("All files","*.*")]
            )
            if filename:
                self.controller.excel_file.set(filename)
                if mode == "trend":
                    self.controller.excel_files = []  # trend 모드에서는 초기화
    
    def load_data(self):
       data_loader = DataLoader()
       data_loader.load_data(self.controller)
    
    def _update_x_range(self):
        """x축 범위 업데이트 및 그래프 다시 그리기"""
        try:
            # 중심이 0으로 설정이 체크되어 있으면 표시용 변수에서 값을 가져오고 원본 변수로 변환
            center_to_zero = False
            if hasattr(self.controller, 'center_to_zero_var') and self.controller.center_to_zero_var.get():
                center_to_zero = True
            
            if center_to_zero:
                # 표시용 변수에서 값 가져오기
                start_x_display_str = self.controller.start_x_display.get()
                end_x_display_str = self.controller.end_x_display.get()
                
                if not start_x_display_str or not start_x_display_str.strip() or not end_x_display_str or not end_x_display_str.strip():
                    import tkinter.messagebox as messagebox
                    messagebox.showwarning("경고", "x축 범위 값을 입력해주세요.")
                    return
                
                try:
                    start_x_display = float(start_x_display_str)
                    end_x_display = float(end_x_display_str)
                except ValueError:
                    import tkinter.messagebox as messagebox
                    messagebox.showerror("오류", "올바른 숫자를 입력해주세요.")
                    return
                
                # 유효성 검사
                if start_x_display >= end_x_display:
                    import tkinter.messagebox as messagebox
                    messagebox.showwarning("경고", "시작 x축 값은 종료 x축 값보다 작아야 합니다.")
                    return
                
                # 변환된 값을 원본 값으로 변환 (데이터가 있는 경우)
                if hasattr(self.controller, 'data') and self.controller.data is not None:
                    try:
                        import pandas as pd
                        x_data_original = pd.to_numeric(self.controller.data["x좌표"], errors="coerce")
                        if len(x_data_original) > 0:
                            center_value = (x_data_original.max() + x_data_original.min()) / 2
                            # 역변환: 변환된 값 -> 원본 값
                            start_x_original = start_x_display + center_value
                            end_x_original = end_x_display + center_value
                            
                            # 원본 변수에 저장
                            self.controller.start_x.set(str(start_x_original))
                            self.controller.end_x.set(str(end_x_original))
                    except Exception:
                        # 변환 실패 시 표시된 값을 그대로 사용
                        self.controller.start_x.set(str(start_x_display))
                        self.controller.end_x.set(str(end_x_display))
                else:
                    # 데이터가 없으면 표시된 값을 그대로 사용
                    self.controller.start_x.set(str(start_x_display))
                    self.controller.end_x.set(str(end_x_display))
            else:
                # 원본 변수에서 값 가져오기
                start_x_str = self.controller.start_x.get()
                end_x_str = self.controller.end_x.get()
                
                if not start_x_str or not start_x_str.strip() or not end_x_str or not end_x_str.strip():
                    import tkinter.messagebox as messagebox
                    messagebox.showwarning("경고", "x축 범위 값을 입력해주세요.")
                    return
                
                try:
                    start_x = float(start_x_str)
                    end_x = float(end_x_str)
                except ValueError:
                    import tkinter.messagebox as messagebox
                    messagebox.showerror("오류", "올바른 숫자를 입력해주세요.")
                    return
                
                # 유효성 검사
                if start_x >= end_x:
                    import tkinter.messagebox as messagebox
                    messagebox.showwarning("경고", "시작 x축 값은 종료 x축 값보다 작아야 합니다.")
                    return
            
            # 그래프 업데이트
            if hasattr(self.controller, 'plot'):
                self.controller.plot()
        except Exception as e:
            import tkinter.messagebox as messagebox
            messagebox.showerror("오류", f"범위 업데이트 중 오류가 발생했습니다.\n{str(e)}")
    
    def _update_y_range(self):
        """y축 범위 업데이트 및 그래프 다시 그리기"""
        try:
            # 입력값 검증 (빈 문자열 처리)
            start_y_str = self.controller.start_y.get()
            end_y_str = self.controller.end_y.get()
            
            if not start_y_str or not start_y_str.strip() or not end_y_str or not end_y_str.strip():
                import tkinter.messagebox as messagebox
                messagebox.showwarning("경고", "y축 범위 값을 입력해주세요.")
                return
            
            try:
                start_y = float(start_y_str)
                end_y = float(end_y_str)
            except ValueError:
                import tkinter.messagebox as messagebox
                messagebox.showerror("오류", "올바른 숫자를 입력해주세요.")
                return
            
            # 유효성 검사
            if start_y >= end_y:
                import tkinter.messagebox as messagebox
                messagebox.showwarning("경고", "시작 y축 값은 종료 y축 값보다 작아야 합니다.")
                return
            
            # 그래프 업데이트
            if hasattr(self.controller, 'plot'):
                self.controller.plot()
        except Exception as e:
            import tkinter.messagebox as messagebox
            messagebox.showerror("오류", f"범위 업데이트 중 오류가 발생했습니다.\n{str(e)}")