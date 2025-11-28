import customtkinter as ctk
import tkinter as tk
import os
from ui.views.sidebar.sidebar_distribution_s import Distribution_Single_Sidebar

class Distribution_Multiple_Sidebar(Distribution_Single_Sidebar):
    def __init__(self, controller):
        super().__init__(controller)
        self.file_list_frame = None
    
    def render_distribution_multiple_content(self, parent):
        """다중 파일 분포도 분석 모드용 사이드바 내용 렌더링"""
        # 온도 데이터 선택 섹션 (부모 클래스의 메서드 사용)
        self._build_temperature_selection_section(parent)
        
        # 파일 목록 섹션 (다중 파일 전용)
        self._build_file_list_section(parent)
        
        # 델타T 모드 설정 섹션
        self._build_delta_t_mode_section(parent)
        
        # 좌표 변환 섹션 (부모 클래스의 메서드 사용)
        self._build_coordinate_conversion_section(parent)
        
        # 전극 설정 섹션 (부모 클래스의 메서드 사용)
        self._build_electrode_settings_section(parent)
    
    def _build_file_list_section(self, parent):
        """추가된 파일 목록 섹션 생성"""
        # 섹션 컨테이너
        container = ctk.CTkFrame(parent, fg_color="transparent")
        container.pack(fill="x", pady=(20, 30))
        
        # 섹션 제목
        self.controller.create_section(container, "추가된 파일 목록")
        
        # 파일 목록을 담을 스크롤 가능한 프레임 (투명한 배경색 - 연한 색상 사용)
        self.file_list_frame = ctk.CTkScrollableFrame(container, fg_color=("#f8f8f8", "#333333"))
        self.file_list_frame.pack(fill="both", expand=True, pady=(5, 0))
        
        # 파일 목록 업데이트
        self._update_file_list()
    
    def _update_file_list(self):
        """파일 목록 UI 업데이트"""
        # 기존 위젯 제거
        if self.file_list_frame is not None:
            for child in self.file_list_frame.winfo_children():
                child.destroy()
        
        # controller에 excel_files가 없으면 초기화
        if not hasattr(self.controller, 'excel_files'):
            self.controller.excel_files = []
        
        # 파일이 없을 때 메시지 표시
        if not self.controller.excel_files:
            no_file_label = ctk.CTkLabel(
                self.file_list_frame,
                text="추가된 파일이 없습니다.\n파일 선택 버튼을 눌러 파일을 추가하세요.",
                font=self.controller.body_font,
                text_color="gray",
                justify="left"
            )
            no_file_label.pack(anchor="w", pady=(5, 0))
            return
        
        # 각 파일에 대해 항목 생성
        for idx, file_path in enumerate(self.controller.excel_files):
            self._create_file_item(file_path, idx)
        
        # 기준 파일 드롭다운 옵션 업데이트
        if hasattr(self, '_update_reference_file_options'):
            self._update_reference_file_options()
    
    def _create_file_item(self, file_path, index):
        """개별 파일 항목 생성"""
        # 파일 항목 프레임 (배경색 없음)
        file_item_frame = ctk.CTkFrame(self.file_list_frame, fg_color="transparent")
        file_item_frame.pack(fill="x", pady=(0, 5), padx=10)
        
        # 파일명 (경로에서 파일명만 추출)
        file_name = os.path.basename(file_path)
        
        # 파일명 레이블 (길면 잘라서 표시)
        max_length = 30
        display_name = file_name if len(file_name) <= max_length else file_name[:max_length-3] + "..."
        
        file_label = ctk.CTkLabel(
            file_item_frame,
            text=display_name,
            font=self.controller.body_font,
            anchor="w"
        )
        file_label.pack(side="left", fill="x", expand=True, padx=(10, 10))
        
        # 툴팁으로 전체 경로 표시 (파일명이 잘렸을 때)
        if len(file_name) > max_length:
            file_label.configure(text=display_name)
            # 툴팁은 customtkinter에서 직접 지원하지 않으므로 생략
        
        # 제거 버튼
        remove_button = ctk.CTkButton(
            file_item_frame,
            text="제거",
            command=lambda idx=index: self._remove_file(idx),
            font=self.controller.body_font,
            width=60,
            height=25,
            fg_color="#ef4444",  # 빨간색
            hover_color="#dc2626",  # 더 진한 빨간색
            text_color="white"
        )
        remove_button.pack(side="right")
    
    def _remove_file(self, index):
        """파일 목록에서 파일 제거"""
        try:
            if hasattr(self.controller, 'excel_files') and index < len(self.controller.excel_files):
                # 파일 제거
                removed_file = self.controller.excel_files.pop(index)
                
                # UI 업데이트
                self._update_file_list()
                
                # excel_file 표시 업데이트
                if len(self.controller.excel_files) == 0:
                    self.controller.excel_file.set("")
                elif len(self.controller.excel_files) == 1:
                    self.controller.excel_file.set(self.controller.excel_files[0])
                else:
                    self.controller.excel_file.set(f"{len(self.controller.excel_files)}개 파일 선택됨")
                
                # 그래프 업데이트 (데이터가 로드되어 있다면)
                if hasattr(self.controller, 'plot'):
                    self.controller.plot()
                
                # 기준 파일 드롭다운 옵션 업데이트
                if hasattr(self, '_update_reference_file_options'):
                    self._update_reference_file_options()
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"파일 제거 중 오류: {e}")
    
    def _build_delta_t_mode_section(self, parent):
        """그래프 타입 설정 섹션 생성"""
        # 변수 초기화 (controller에 저장)
        if not hasattr(self.controller, "temperature_mode_var"):
            self.controller.temperature_mode_var = tk.BooleanVar(value=True)  # 기본값: 온도 모드
        if not hasattr(self.controller, "delta_t_mode_var"):
            self.controller.delta_t_mode_var = tk.BooleanVar(value=False)
        if not hasattr(self.controller, "reference_file_var"):
            self.controller.reference_file_var = tk.StringVar(value="")
        if not hasattr(self.controller, "show_baseline_var"):
            self.controller.show_baseline_var = tk.BooleanVar(value=False)
        
        # 인스턴스 변수로도 저장
        self.temperature_mode_var = self.controller.temperature_mode_var
        self.delta_t_mode_var = self.controller.delta_t_mode_var
        self.reference_file_var = self.controller.reference_file_var
        self.show_baseline_var = self.controller.show_baseline_var
        
        # 섹션 컨테이너
        delta_t_container = ctk.CTkFrame(parent, fg_color="transparent")
        delta_t_container.pack(fill="x", pady=(0, 30))
        
        # 섹션 제목
        self.controller.create_section(delta_t_container, "그래프 타입")
        
        # 체크박스 프레임
        checkbox_frame = ctk.CTkFrame(delta_t_container, fg_color="transparent")
        checkbox_frame.pack(fill="x", pady=(0, 10))
        
        # 온도 모드 체크박스
        temperature_checkbox = ctk.CTkCheckBox(
            checkbox_frame,
            text="온도",
            variable=self.temperature_mode_var,
            font=self.controller.body_font,
            checkbox_height=15,
            checkbox_width=15,
            command=lambda: self._on_temperature_checkbox_changed()
        )
        temperature_checkbox.pack(side="left", padx=(0, 15))
        
        # 델타T 모드 체크박스
        delta_t_checkbox = ctk.CTkCheckBox(
            checkbox_frame,
            text="△T",
            variable=self.delta_t_mode_var,
            font=self.controller.body_font,
            checkbox_height=15,
            checkbox_width=15,
            command=lambda: self._on_delta_t_checkbox_changed()
        )
        delta_t_checkbox.pack(side="left")
        
        # 업데이트 버튼 (같은 줄 오른쪽에 배치)
        update_button = ctk.CTkButton(
            checkbox_frame,
            text="업데이트",
            command=self._on_update_button_clicked,
            font=self.controller.body_font,
            width=70,
            height=28
        )
        update_button.pack(side="right")
        
        # 델타T 모드일 때만 표시되는 옵션 프레임
        self.delta_t_options_frame = ctk.CTkFrame(delta_t_container, fg_color="transparent")
        # 초기 상태는 숨김 (델타T 선택 시에만 표시)
        if self.delta_t_mode_var.get():
            self.delta_t_options_frame.pack(fill="x", pady=(0, 10))
        else:
            self.delta_t_options_frame.pack_forget()
        
        # 기준 파일 선택 프레임
        reference_frame = ctk.CTkFrame(self.delta_t_options_frame, fg_color="transparent")
        reference_frame.pack(fill="x", pady=(0, 10))
        
        reference_label = ctk.CTkLabel(
            reference_frame,
            text="기준 파일:",
            font=self.controller.body_font
        )
        reference_label.pack(side="left", padx=(0, 10))
        
        # 기준 파일 드롭다운 (CTkComboBox 사용)
        # 추가된 파일 목록으로만 구성
        file_names = [os.path.basename(f) for f in self.controller.excel_files] if hasattr(self.controller, 'excel_files') and self.controller.excel_files else []
        if not file_names:
            reference_options = ["파일을 추가하세요"]
            initial_value = "파일을 추가하세요"
            state = "disabled"
        else:
            reference_options = file_names
            initial_value = file_names[0] if self.reference_file_var.get() not in file_names else self.reference_file_var.get()
            state = "normal"
        
        self.reference_file_combobox = ctk.CTkComboBox(
            reference_frame,
            variable=self.reference_file_var,
            values=reference_options,
            font=self.controller.body_font,
            width=200,
            state=state,
            command=self._on_reference_file_changed
        )
        self.reference_file_combobox.pack(side="left", fill="x", expand=True)
        self.reference_file_var.set(initial_value)
        
        # 기준선 표시 체크박스
        baseline_checkbox = ctk.CTkCheckBox(
            self.delta_t_options_frame,
            text="기준선 표시",
            variable=self.show_baseline_var,
            font=self.controller.body_font,
            checkbox_height=15,
            checkbox_width=15,
            command=self._on_baseline_checkbox_changed
        )
        baseline_checkbox.pack(anchor="w")
    
    def _update_reference_file_options(self):
        """기준 파일 드롭다운 옵션 업데이트"""
        if hasattr(self, 'reference_file_combobox'):
            file_names = [os.path.basename(f) for f in self.controller.excel_files] if hasattr(self.controller, 'excel_files') and self.controller.excel_files else []
            if not file_names:
                self.reference_file_combobox.configure(values=["파일을 추가하세요"])
                self.reference_file_var.set("파일을 추가하세요")
                self.reference_file_combobox.configure(state="disabled")
            else:
                self.reference_file_combobox.configure(values=file_names)
                # 현재 선택된 값이 유효한지 확인, 아니면 첫 번째 파일로 설정
                current_selection = self.reference_file_var.get()
                if current_selection not in file_names:
                    self.reference_file_var.set(file_names[0])
                self.reference_file_combobox.configure(state="normal")
    
    def _on_temperature_checkbox_changed(self):
        """온도 체크박스 변경 시 호출"""
        if self.temperature_mode_var.get():
            # 온도가 선택되면 델타T는 해제
            self.delta_t_mode_var.set(False)
            self.delta_t_options_frame.pack_forget()
        else:
            # 온도가 해제되고 델타T도 해제되어 있으면 온도를 다시 선택
            if not self.delta_t_mode_var.get():
                self.temperature_mode_var.set(True)
    
    def _on_delta_t_checkbox_changed(self):
        """델타T 체크박스 변경 시 호출"""
        if self.delta_t_mode_var.get():
            # 델타T가 선택되면 온도는 해제
            self.temperature_mode_var.set(False)
            self.delta_t_options_frame.pack(fill="x", pady=(0, 10))
        else:
            # 델타T가 해제되고 온도도 해제되어 있으면 델타T를 다시 선택하거나 온도를 선택
            if not self.temperature_mode_var.get():
                self.temperature_mode_var.set(True)
                self.delta_t_options_frame.pack_forget()
            else:
                self.delta_t_options_frame.pack_forget()
    
    def _on_update_button_clicked(self):
        """업데이트 버튼 클릭 시 호출"""
        # 그래프 업데이트
        if hasattr(self.controller, 'plot'):
            self.controller.plot()
    
    def _on_reference_file_changed(self, selected_file):
        """기준 파일 드롭다운 변경 시 호출"""
        # 그래프 업데이트
        if hasattr(self.controller, 'plot'):
            self.controller.plot()
    
    def _on_baseline_checkbox_changed(self):
        """기준선 표시 체크박스 변경 시 호출"""
        # 그래프 업데이트
        if hasattr(self.controller, 'plot'):
            self.controller.plot()
    