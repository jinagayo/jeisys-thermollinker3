import customtkinter as ctk
import tkinter as tk

class Trend_Sidebar():
    def __init__(self, controller):
        self.controller = controller

        # controller에도 smoothing 변수 저장 (plot에서 접근하기 위해)
        if not hasattr(self.controller, "smoothing_enabled"):
            self.controller.smoothing_enabled = tk.BooleanVar(value=False)
        if not hasattr(self.controller, "smoothing_factor"):
            self.controller.smoothing_factor = tk.StringVar(value="1")
        # 인스턴스 변수로도 저장 (UI에서 직접 접근하기 위해)
        self.smoothing_enabled = self.controller.smoothing_enabled
        self.smoothing_factor = self.controller.smoothing_factor



    def render_trend_content(self, parent):
        # 온도 데이터 선택 섹션 (맨 위에 배치)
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
        
        # 그래프 타입 선택 섹션
        self._build_chart_type_section(parent)
        # 스무딩 설정 섹션
        self._smoothing_section(parent)

    
    def _update_temperature_checkboxes(self):
        """온도 데이터 체크박스 생성 및 갱신 (Trend_Sidebar 전용)"""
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

        # 컨트롤러에서 컬럼 목록 가져오기 (y_labels 사용)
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

    
    def _build_chart_type_section(self, parent):
        """그래프 타입 선택 섹션 생성"""
        chart_type_container = ctk.CTkFrame(parent, fg_color="transparent")
        chart_type_container.pack(fill="x", pady=(0, 30))
        
        chart_type_title = ctk.CTkLabel(
            chart_type_container, 
            text="그래프 타입", 
            font=self.controller.section_title_font
        )
        chart_type_title.pack(anchor="w", pady=(0, 8))
        
        # 그래프 타입 옵션
        chart_types = [
            ("온도", "온도"),
            ("ΔT", "ΔT")
        ]
        
        chart_type_frame = ctk.CTkFrame(chart_type_container, fg_color="transparent")
        chart_type_frame.pack(fill="x")
        
        # 라디오 버튼들을 담을 프레임
        radio_frame = ctk.CTkFrame(chart_type_frame, fg_color="transparent")
        radio_frame.pack(side="left", fill="x", expand=True)
        
        for text, value in chart_types:
            radio = ctk.CTkRadioButton(
                radio_frame,
                text=text,
                font=self.controller.body_font,
                variable=self.controller.chart_type,
                value=value,
                fg_color="#2563eb",
                border_width_unchecked=2,
                border_width_checked=4,
                radiobutton_width=16,
                radiobutton_height=16,
                hover_color="#93c5fd"
                # command 제거 - 업데이트 버튼을 눌러야만 반영됨
            )
            radio.pack(side="left", pady=3, padx=(0, 5))
        
        # 업데이트 버튼
        update_button = ctk.CTkButton(
            chart_type_frame,
            text="업데이트",
            font=self.controller.body_font,
            command=lambda: self.controller.plot() if hasattr(self.controller, 'plot') else None,
            width=70,
            height=28
        )
        update_button.pack(side="right", padx=(5, 0))
        

    
    def _smoothing_section(self, parent):
        """스무딩 설정 섹션 생성"""
        smoothing_container = ctk.CTkFrame(parent, fg_color="transparent")
        smoothing_container.pack(fill="x", pady=(0, 10))
        
        smoothing_title = ctk.CTkLabel(
            smoothing_container, 
            text="스무딩 설정", 
            font=self.controller.section_title_font
        )
        smoothing_title.pack(anchor="w", pady=(0, 8))
        
        # 체크박스와 입력 필드를 같은 행에 배치하기 위한 프레임
        smoothing_row_frame = ctk.CTkFrame(smoothing_container, fg_color="transparent")
        smoothing_row_frame.pack(fill="x", pady=(0, 5))
        
        # 스무딩 사용 체크박스
        smoothing_checkbox = ctk.CTkCheckBox(
            smoothing_row_frame,
            text="스무딩 사용",
            font=self.controller.body_font,
            checkbox_height=15,
            checkbox_width=15,
            variable=self.smoothing_enabled,
            command=self._on_smoothing_toggle
        )
        smoothing_checkbox.pack(side="left", padx=(0, 10))
        
        # 스무딩 강도 입력 필드 (인스턴스 변수로 저장하여 나중에 접근 가능하도록)
        self._strength_frame = ctk.CTkFrame(smoothing_row_frame, fg_color="transparent")
        # 초기 상태 설정 (체크박스 상태에 따라 표시/숨김)
        if self.smoothing_enabled.get():
            self._strength_frame.pack(side="left", fill="x", expand=True)
        else:
            self._strength_frame.pack_forget()
        
        strength_label = ctk.CTkLabel(
            self._strength_frame,
            text="스무딩 강도:",
            font=self.controller.body_font
        )
        strength_label.pack(side="left", padx=(0, 5))
        
        # 입력 필드와 스피너를 담을 프레임
        entry_spinner_frame = ctk.CTkFrame(self._strength_frame, fg_color="transparent")
        entry_spinner_frame.pack(side="left")
        
        # 숫자 입력 필드 (스피너용)
        smoothing_entry = ctk.CTkEntry(
            entry_spinner_frame, 
            textvariable=self.smoothing_factor, 
            width=80
        )
        smoothing_entry.pack(side="left")
        
        # 입력 필드 값 변경 시 그래프 업데이트 (debounce 적용)
        def on_smoothing_factor_change(*args):
            """스무딩 강도 값 변경 시 그래프 업데이트"""
            if hasattr(self.controller, '_smoothing_update_timer'):
                try:
                    self.controller.after_cancel(self.controller._smoothing_update_timer)
                except:
                    pass
            
            def delayed_update():
                try:
                    if hasattr(self.controller, 'plot'):
                        self.controller.plot()
                except Exception:
                    pass
                finally:
                    if hasattr(self.controller, '_smoothing_update_timer'):
                        self.controller._smoothing_update_timer = None
            
            if not hasattr(self.controller, '_smoothing_update_timer'):
                self.controller._smoothing_update_timer = None
            
            self.controller._smoothing_update_timer = self.controller.after(300, delayed_update)
        
        self.smoothing_factor.trace_add('write', on_smoothing_factor_change)
        
        # 스피너 버튼 프레임
        spinner_frame = ctk.CTkFrame(entry_spinner_frame, fg_color="transparent", width=20)
        spinner_frame.pack(side="left", padx=(2, 0))
        
        # 증가 버튼
        up_button = ctk.CTkButton(
            spinner_frame,
            text="▲",
            width=18,
            height=10,
            font=ctk.CTkFont(size=8),
            command=lambda: self._increment_smoothing()
        )
        up_button.pack()
        
        # 감소 버튼
        down_button = ctk.CTkButton(
            spinner_frame,
            text="▼",
            width=18,
            height=10,
            font=ctk.CTkFont(size=8),
            command=lambda: self._decrement_smoothing()
        )
        down_button.pack()
    
    def _on_smoothing_toggle(self):
        """스무딩 체크박스 변경 시 그래프 업데이트 및 strength_frame 표시/숨김"""
        # strength_frame 찾기
        if hasattr(self, '_strength_frame'):
            if self.smoothing_enabled.get():
                # 체크되었으면 표시 (같은 행에)
                self._strength_frame.pack(side="left", fill="x", expand=True)
            else:
                # 체크 해제되었으면 숨김
                self._strength_frame.pack_forget()
        
        if hasattr(self.controller, 'plot'):
            try:
                self.controller.plot()
            except Exception:
                pass
    
    def _increment_smoothing(self):
        """스무딩 강도 증가"""
        try:
            current_value = float(self.smoothing_factor.get())
            new_value = min(100, current_value + 1)  # 최대값 100으로 제한
            self.smoothing_factor.set(str(int(new_value)))
            # 그래프 즉시 업데이트
            if hasattr(self.controller, 'plot'):
                try:
                    self.controller.plot()
                except Exception:
                    pass
        except (ValueError, AttributeError):
            pass
    
    def _decrement_smoothing(self):
        """스무딩 강도 감소"""
        try:
            current_value = float(self.smoothing_factor.get())
            new_value = max(1, current_value - 1)  # 최소값 1로 제한
            self.smoothing_factor.set(str(int(new_value)))
            # 그래프 즉시 업데이트
            if hasattr(self.controller, 'plot'):
                try:
                    self.controller.plot()
                except Exception:
                    pass
        except (ValueError, AttributeError):
            pass

