import customtkinter as ctk
import tkinter as tk
from ui.views.electrode_settings import ElectrodeSettingsWindow

class Distribution_Single_Sidebar():
     def __init__(self, controller):
        self.controller = controller

     def render_distribution_single_content(self, parent):
        # 온도 데이터 선택 섹션
        self._build_temperature_selection_section(parent)
        
        # 좌표 변환 섹션 추가
        self._build_coordinate_conversion_section(parent)
        
        # 전극 설정 섹션 추가
        self._build_electrode_settings_section(parent)
    
     def _build_temperature_selection_section(self, parent):
        """온도 데이터 선택 섹션 생성"""
        # 섹션 컨테이너
        container = ctk.CTkFrame(parent, fg_color="transparent")
        container.pack(fill="x", pady=(0, 30))

        # 섹션 제목
        self.controller.create_section(container, "온도 데이터 선택")

        # 체크박스를 담을 프레임
        self.temp_select_frame = ctk.CTkFrame(container, fg_color="transparent")
        self.temp_select_frame.pack(fill="x", expand=True)

        self.temp_checkboxes = {}
        # 데이터 기반으로 체크박스 생성
        self._update_temperature_checkboxes()

     def _update_temperature_checkboxes(self):
        """온도 데이터 체크박스 생성 및 갱신 (Distribution_Single_Sidebar 전용)"""
        # temp_select_frame이 없으면 생성하지 않음
        if not hasattr(self, 'temp_select_frame'):
            return
            
        # 기존 위젯 제거
        for child in self.temp_select_frame.winfo_children():
            child.destroy()
        
        # controller.temp_vars 초기화 확인
        if not hasattr(self.controller, "temp_vars"):
            self.controller.temp_vars = {}
        else:
            # 기존 temp_vars 초기화 (새로운 데이터에 맞게 갱신)
            self.controller.temp_vars.clear()

        # 컨트롤러에서 컬럼 목록 가져오기 (temperature_columns 또는 y_labels 사용)
        cols = getattr(self.controller, "temperature_columns", None)
        if not cols:
            # y_labels도 확인 (데이터 로드 후 설정될 수 있음)
            cols = getattr(self.controller, "y_labels", None)
        
        if not cols:
            ctk.CTkLabel(self.temp_select_frame, text="데이터를 로드해주세요.").pack(anchor="w")
            return


        for idx, col in enumerate(cols):
            var = tk.BooleanVar(value=(idx == 0))
            self.controller.temp_vars[col] = var  # controller에도 저장

            def update_graph(col_name=col):
                """체크박스 변경 시 그래프 업데이트 (즉시 반영)"""
                # 이전 타이머 취소 (중복 업데이트 방지)
                if hasattr(self.controller, '_graph_update_timer') and self.controller._graph_update_timer is not None:
                    try:
                        self.controller.after_cancel(self.controller._graph_update_timer)
                    except:
                        pass

                # 약간의 지연 후 그래프 업데이트 (debounce - 빠른 연속 클릭 방지)
                def delayed_update():
                    try:
                        if hasattr(self.controller, 'plot'):
                            self.controller.plot()
                    except Exception as e:
                        import traceback
                        traceback.print_exc()
                    finally:
                        # 타이머 초기화
                        if hasattr(self.controller, '_graph_update_timer'):
                            self.controller._graph_update_timer = None
                
                # 타이머 초기화 확인
                if not hasattr(self.controller, '_graph_update_timer'):
                    self.controller._graph_update_timer = None
                
                # 즉시 업데이트 (지연 없이)
                try:
                    if hasattr(self.controller, 'plot'):
                        self.controller.plot()
                except Exception as e:
                    import traceback
                    traceback.print_exc()

            cb = ctk.CTkCheckBox(
                self.temp_select_frame,
                text=str(col),
                font=self.controller.body_font,
                checkbox_height=15,
                checkbox_width=15,
                variable=var,
                command=update_graph
            )
            cb.pack(anchor="w", pady=2)

        # 체크박스 생성 후 첫 번째 항목이 선택되어 있으면 그래프 그리기
        if cols and hasattr(self.controller, 'plot'):
            # 약간의 지연 후 그래프 그리기 (UI 업데이트 완료 후)
            self.controller.after(100, lambda: self.controller.plot())
    
     def _build_coordinate_conversion_section(self, parent):
        """좌표 변환 섹션 생성"""
        # 변수 초기화 (controller에 저장)
        if not hasattr(self.controller, "mm_value_var"):
            self.controller.mm_value_var = tk.DoubleVar(value=10.0)
        if not hasattr(self.controller, "px_value_var"):
            self.controller.px_value_var = tk.DoubleVar(value=38.0)
        if not hasattr(self.controller, "center_to_zero_var"):
            self.controller.center_to_zero_var = tk.BooleanVar(value=True)
        
        # 인스턴스 변수로도 저장
        self.mm_value_var = self.controller.mm_value_var
        self.px_value_var = self.controller.px_value_var
        self.center_to_zero_var = self.controller.center_to_zero_var
        
        # 섹션 컨테이너
        conversion_container = ctk.CTkFrame(parent, fg_color="transparent")
        conversion_container.pack(fill="x", pady=(0, 30))
        
        # 섹션 제목
        self.controller.create_section(conversion_container, "좌표 변환 (px → mm)")
        
        # 변환 입력 필드 프레임
        conversion_frame = ctk.CTkFrame(conversion_container, fg_color="transparent")
        conversion_frame.pack(fill="x", pady=(0, 10))
        
        # 기준 레이블 및 입력 필드
        standard_label = ctk.CTkLabel(
            conversion_frame,
            text="기준:",
            font=self.controller.body_font
        )
        standard_label.pack(side="left", padx=(0, 5))
        
        mm_entry = ctk.CTkEntry(
            conversion_frame,
            textvariable=self.mm_value_var,
            width=60,
            font=self.controller.body_font
        )
        mm_entry.pack(side="left", padx=(0, 5))
        
        mm_label = ctk.CTkLabel(
            conversion_frame,
            text="mm",
            font=self.controller.body_font
        )
        mm_label.pack(side="left", padx=(0, 5))
        
        # 등호 표시
        equals_label = ctk.CTkLabel(
            conversion_frame,
            text="=",
            font=self.controller.body_font
        )
        equals_label.pack(side="left", padx=(5, 5))
        
        # px 입력 필드
        px_entry = ctk.CTkEntry(
            conversion_frame,
            textvariable=self.px_value_var,
            width=60,
            font=self.controller.body_font
        )
        px_entry.pack(side="left", padx=(0, 5))
        
        px_label = ctk.CTkLabel(
            conversion_frame,
            text="px",
            font=self.controller.body_font
        )
        px_label.pack(side="left", padx=(0, 10))
        
        # 변환 적용 버튼 (같은 줄 오른쪽에 배치)
        apply_button = ctk.CTkButton(
            conversion_frame,
            text="변환 적용",
            command=self._apply_coordinate_conversion,
            font=self.controller.body_font,
            width=100,
            height=30
        )
        apply_button.pack(side="right")
        
        # 중심을 0으로 설정 체크박스
        center_checkbox = ctk.CTkCheckBox(
            conversion_container,
            text="중심을 0으로 설정",
            variable=self.center_to_zero_var,
            font=self.controller.body_font,
            checkbox_height=15,
            checkbox_width=15,
            command=self._apply_coordinate_conversion
        )
        center_checkbox.pack(anchor="w")
    
     def _apply_coordinate_conversion(self):
        """좌표 변환 적용 및 그래프 업데이트"""
        try:
            # 입력 필드의 textvariable 업데이트 (체크박스 상태에 따라)
            center_to_zero = self.center_to_zero_var.get()
            if hasattr(self.controller, 'start_x_entry') and hasattr(self.controller, 'end_x_entry'):
                if center_to_zero:
                    # 표시용 변수 사용
                    self.controller.start_x_entry.configure(textvariable=self.controller.start_x_display)
                    self.controller.end_x_entry.configure(textvariable=self.controller.end_x_display)
                else:
                    # 원본 변수 사용
                    self.controller.start_x_entry.configure(textvariable=self.controller.start_x)
                    self.controller.end_x_entry.configure(textvariable=self.controller.end_x)
            
            # 데이터가 있으면 다시 로드하여 변환 적용
            if hasattr(self.controller, "excel_file") and self.controller.excel_file.get():
                from core.distribution import DistributionAnalyzer
                import pandas as pd
                
                distribution_analyzer = DistributionAnalyzer()
                distribution_analyzer.load_distribution_data(self.controller)
                
                # 좌표 변환 후 x축 범위 자동 계산 및 업데이트
                # 여러 파일 모드인 경우 모든 파일의 범위를 고려
                mode = self.controller.selected_mode.get()
                if mode == "distribution_multiple" and hasattr(self.controller, 'multiple_data') and self.controller.multiple_data:
                    # 여러 파일 모드: 모든 파일의 x좌표 범위 계산
                    x_min = float("inf")
                    x_max = -float("inf")
                    
                    for file_data in self.controller.multiple_data:
                        if file_data is not None and not file_data.empty and "x좌표" in file_data.columns:
                            x_data = pd.to_numeric(file_data["x좌표"], errors="coerce")
                            valid_x_data = x_data.dropna()
                            
                            if not valid_x_data.empty:
                                x_min = min(x_min, float(valid_x_data.min()))
                                x_max = max(x_max, float(valid_x_data.max()))
                    
                    if x_min != float("inf") and x_max != -float("inf"):
                        # center_to_zero 모드가 아니면 원본 범위 업데이트
                        if not center_to_zero:
                            try:
                                self.controller.start_x.set(str(x_min))
                                self.controller.end_x.set(str(x_max))
                            except Exception:
                                pass
                        else:
                            # center_to_zero 모드면 변환된 범위 계산
                            transformed_start = -(x_min + x_max) / 2
                            transformed_end = (x_min + x_max) / 2
                            
                            # 원본 범위는 변환 전 값 유지
                            try:
                                self.controller.start_x.set(str(x_min))
                                self.controller.end_x.set(str(x_max))
                            except Exception:
                                pass
                            
                            # 표시용 범위 업데이트
                            if hasattr(self.controller, 'start_x_display') and hasattr(self.controller, 'end_x_display'):
                                try:
                                    self.controller.start_x_display.set(str(transformed_start))
                                    self.controller.end_x_display.set(str(transformed_end))
                                except Exception:
                                    pass
                elif hasattr(self.controller, 'data') and self.controller.data is not None:
                    # 단일 파일 모드: 현재 데이터의 x좌표 범위 계산
                    if "x좌표" in self.controller.data.columns:
                        x_data = pd.to_numeric(self.controller.data["x좌표"], errors="coerce")
                        valid_x_data = x_data.dropna()
                        
                        if not valid_x_data.empty:
                            x_min = float(valid_x_data.min())
                            x_max = float(valid_x_data.max())
                            
                            # center_to_zero 모드가 아니면 원본 범위 업데이트
                            if not center_to_zero:
                                try:
                                    self.controller.start_x.set(str(x_min))
                                    self.controller.end_x.set(str(x_max))
                                except Exception:
                                    pass
                            else:
                                # center_to_zero 모드면 변환된 범위 계산
                                transformed_start = -(x_min + x_max) / 2
                                transformed_end = (x_min + x_max) / 2
                                
                                # 원본 범위는 변환 전 값 유지
                                try:
                                    self.controller.start_x.set(str(x_min))
                                    self.controller.end_x.set(str(x_max))
                                except Exception:
                                    pass
                                
                                # 표시용 범위 업데이트
                                if hasattr(self.controller, 'start_x_display') and hasattr(self.controller, 'end_x_display'):
                                    try:
                                        self.controller.start_x_display.set(str(transformed_start))
                                        self.controller.end_x_display.set(str(transformed_end))
                                    except Exception:
                                        pass
                
                # 체크박스 갱신
                if hasattr(self, '_update_temperature_checkboxes'):
                    self._update_temperature_checkboxes()
                
                # 그래프 업데이트
                if hasattr(self.controller, 'plot'):
                    self.controller.plot()
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"좌표 변환 적용 중 오류: {e}")
    
     def _build_electrode_settings_section(self, parent):
        """전극 설정 섹션 생성"""
        # 변수 초기화 (controller에 저장)
        if not hasattr(self.controller, "show_electrode_var"):
            self.controller.show_electrode_var = tk.BooleanVar(value=False)
        if not hasattr(self.controller, "anode_position"):
            self.controller.anode_position = tk.DoubleVar(value=0.0)
        if not hasattr(self.controller, "cathode_position"):
            self.controller.cathode_position = tk.DoubleVar(value=0.0)
        
        # 인스턴스 변수로도 저장
        self.show_electrode_var = self.controller.show_electrode_var
        
        # 전극 설정 창 인스턴스 생성
        self.electrode_settings_window = ElectrodeSettingsWindow(self.controller, self.controller)
        
        # 섹션 컨테이너
        electrode_container = ctk.CTkFrame(parent, fg_color="transparent")
        electrode_container.pack(fill="x", pady=(0, 30))
        
        # 섹션 제목
        self.controller.create_section(electrode_container, "전극 설정")
        
        # 체크박스와 버튼을 담을 프레임
        electrode_control_frame = ctk.CTkFrame(electrode_container, fg_color="transparent")
        electrode_control_frame.pack(fill="x", pady=(0, 0))
        
        # 전극 표시 체크박스
        electrode_checkbox = ctk.CTkCheckBox(
            electrode_control_frame,
            text="전극 표시",
            variable=self.show_electrode_var,
            font=self.controller.body_font,
            checkbox_height=15,
            checkbox_width=15,
            command=self._on_electrode_checkbox_changed
        )
        electrode_checkbox.pack(side="left", anchor="w")
        
        # 전극 설정 버튼
        self.electrode_settings_button = ctk.CTkButton(
            electrode_control_frame,
            text="전극 설정",
            command=self._open_electrode_position_window,
            font=self.controller.body_font,
            width=100,
            height=30,
            state="disabled"  # 초기 상태는 비활성화
        )
        self.electrode_settings_button.pack(side="left", padx=(10, 0))
    
     def _on_electrode_checkbox_changed(self):
        """전극 표시 체크박스 변경 시 호출"""
        if self.show_electrode_var.get():
            # 체크되면 전극 설정 버튼 활성화
            if hasattr(self, 'electrode_settings_button'):
                self.electrode_settings_button.configure(state="normal")
            # 그래프 업데이트
            if hasattr(self.controller, 'plot'):
                self.controller.plot()
        else:
            # 체크 해제되면 전극 설정 버튼 비활성화
            if hasattr(self, 'electrode_settings_button'):
                self.electrode_settings_button.configure(state="disabled")
            # 열려있는 창 닫기
            if hasattr(self, 'electrode_settings_window'):
                self.electrode_settings_window.close()
            # 그래프 업데이트
            if hasattr(self.controller, 'plot'):
                self.controller.plot()
    
     def _open_electrode_position_window(self):
        """전극 위치 설정 창 열기"""
        if hasattr(self, 'electrode_settings_window'):
            self.electrode_settings_window.open()