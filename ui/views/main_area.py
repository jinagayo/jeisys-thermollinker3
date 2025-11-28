import customtkinter as ctk
import tkinter as tk

class MainArea():
    def __init__(self, controller):
        self.controller = controller

    def build(self):
        # 메인 프레임
        main_frame = ctk.CTkFrame(self.controller, fg_color="transparent", corner_radius=0)
        main_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)

        # 메인 영역 내부 구조
        # 메인 헤더
        header = ctk.CTkFrame(main_frame, height=120, fg_color="transparent")

        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20,0))
        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text="온도 분석 시스템",
            font = self.controller.heading_font
        )
        title.grid(row=0, column=0, sticky="n", padx=(0,20))

        # 상단 툴바 (헤더 내부)
        toolbar = ctk.CTkFrame(header, height=60, corner_radius=0, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", pady=(20,0))
        toolbar.grid_columnconfigure(1, weight=1)

        # 왼쪽 버튼들
        left_buttons = ctk.CTkFrame(toolbar, fg_color="transparent")
        left_buttons.pack(side="left", padx=15, pady=10)

        grid_check = ctk.CTkCheckBox(
            left_buttons, 
            text="그리드 표시",
            variable=self.controller.show_grid,
            font=self.controller.body_font,
            checkbox_width=20,
            checkbox_height=20,
            command = self._update_grid,
        )
        grid_check.pack(side="left", padx=5)

        # 오른쪽 버튼들
        right_buttons = ctk.CTkFrame(toolbar, fg_color="transparent")
        right_buttons.pack(side="right", padx=15, pady=10)
        
        # 그래프 설정 버튼 (이모티콘만 표시, 저장 버튼 왼쪽에 배치)
        # Windows에서 이모티콘 표시를 위해 Segoe UI Emoji 폰트 사용 시도
        try:
            emoji_font = ctk.CTkFont(family="Segoe UI Emoji", size=18)
        except:
            try:
                emoji_font = ctk.CTkFont(family="Segoe UI Symbol", size=18)
            except:
                emoji_font = ctk.CTkFont(size=18)
        
        settings_button = ctk.CTkButton(
            right_buttons,
            text="⚙",
            font=emoji_font,
            width=36,
            height=36,
            command=self._open_graph_settings_dialog,
            fg_color="#f3f4f6",
            hover_color="#d1d5db",
            corner_radius=6,
            border_width=0,
            text_color="#374151"
        )
        settings_button.pack(side="left", padx=5)

        # 저장 버튼 (그래프를 이미지로 저장)
        save_button = ctk.CTkButton(
            right_buttons,
            text="💾 저장",
            font=self.controller.body_font,
            width=100,
            command=self._save_chart_as_image
        )
        save_button.pack(side="left", padx=5)

        # 차트 영역
        chart_container = ctk.CTkFrame(main_frame, fg_color="transparent")
        chart_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0,20))
        chart_container.grid_rowconfigure(0, weight=1)
        chart_container.grid_columnconfigure(0, weight=1)

        # Matplotlib 차트
        self.chart_frame = ctk.CTkFrame(chart_container)
        self.chart_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=(0,20))
        self.chart_frame.grid_rowconfigure(0, weight=1)
        self.chart_frame.grid_columnconfigure(0, weight=1)

    
    def _update_grid(self):
        """그리드 체크박스 변경 시 그래프 업데이트"""
        if hasattr(self.controller, 'plot'):
            try:
                self.controller.plot()
            except Exception:
                pass
    
    def _save_chart_as_image(self):
        """그래프를 이미지 파일로 저장"""
        from tkinter import filedialog
        import os
        from datetime import datetime
        
        # 현재 그래프가 있는지 확인
        if not hasattr(self, 'chart_canvas') or self.chart_canvas is None:
            import tkinter.messagebox as messagebox
            messagebox.showwarning("경고", "저장할 그래프가 없습니다.")
            return
        
        # 기본 파일명 생성 (현재 시간 기반)
        default_filename = f"graph_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        # 파일 저장 대화상자
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG 파일", "*.png"),
                ("PDF 파일", "*.pdf"),
                ("SVG 파일", "*.svg"),
                ("모든 파일", "*.*")
            ],
            initialfile=default_filename,
            title="그래프 저장"
        )
        
        if file_path:
            try:
                # Figure 객체 가져오기
                fig = self.chart_canvas.figure
                
                # 이미지로 저장
                fig.savefig(file_path, dpi=300, bbox_inches='tight', facecolor='white')
                
                import tkinter.messagebox as messagebox
                messagebox.showinfo("성공", f"그래프가 저장되었습니다.\n{file_path}")
            except Exception as e:
                import tkinter.messagebox as messagebox
                messagebox.showerror("오류", f"그래프 저장 중 오류가 발생했습니다.\n{str(e)}")
    
    def _open_graph_settings_dialog(self):
        """그래프 설정 다이얼로그 열기"""
        dialog = ctk.CTkToplevel(self.controller)
        dialog.title("그래프 설정")
        dialog.geometry("500x600")
        dialog.transient(self.controller)
        dialog.grab_set()
        
        # 다이얼로그가 부모 창 중앙에 위치하도록
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (600 // 2)
        dialog.geometry(f"500x600+{x}+{y}")
        
        # 메인 프레임 (스크롤 가능)
        main_frame = ctk.CTkFrame(dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 스크롤 가능한 프레임
        scrollable_frame = ctk.CTkScrollableFrame(main_frame)
        scrollable_frame.pack(fill="both", expand=True)
        
        # 제목 설정 섹션
        title_frame = ctk.CTkFrame(scrollable_frame, fg_color="transparent")
        title_frame.pack(fill="x", pady=(0, 15))
        
        # 제목 표시 체크박스
        show_title_check = ctk.CTkCheckBox(
            title_frame,
            text="제목 표시",
            variable=self.controller.show_title,
            font=self.controller.body_font,
            checkbox_height=15,
            checkbox_width=15
        )
        show_title_check.pack(anchor="w", pady=(0, 10))
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="그래프 제목:",
            font=self.controller.body_font
        )
        title_label.pack(anchor="w", pady=(0, 5))
        
        title_entry = ctk.CTkEntry(
            title_frame,
            textvariable=self.controller.graph_title,
            font=self.controller.body_font,
            width=350
        )
        title_entry.pack(fill="x", pady=(0, 5))
        
        title_hint = ctk.CTkLabel(
            title_frame,
            text="(비워두면 기본 제목 사용)",
            font=self.controller.caption_font,
            text_color="gray"
        )
        title_hint.pack(anchor="w")
        
        # 범례 설정 섹션
        legend_frame = ctk.CTkFrame(scrollable_frame, fg_color="transparent")
        legend_frame.pack(fill="x", pady=(0, 15))
        
        show_legend_check = ctk.CTkCheckBox(
            legend_frame,
            text="범례 표시",
            variable=self.controller.show_legend,
            font=self.controller.body_font,
            checkbox_height=15,
            checkbox_width=15
        )
        show_legend_check.pack(anchor="w", pady=(0, 10))
        
        location_frame = ctk.CTkFrame(legend_frame, fg_color="transparent")
        location_frame.pack(fill="x")
        
        location_label = ctk.CTkLabel(
            location_frame,
            text="범례 위치:",
            font=self.controller.body_font
        )
        location_label.pack(side="left", padx=(20, 10))
        
        location_options = ["best", "upper right", "upper left", "lower right", "lower left", "right", "center left", "center right", "lower center", "upper center", "center"]
        location_combo = ctk.CTkComboBox(
            location_frame,
            variable=self.controller.legend_location,
            values=location_options,
            font=self.controller.body_font,
            width=200,
            state="readonly"
        )
        location_combo.pack(side="left", fill="x", expand=True)
        
        # 범례 이름 설정 섹션
        legend_labels_frame = ctk.CTkFrame(scrollable_frame, fg_color="transparent")
        legend_labels_frame.pack(fill="x", pady=(0, 15))
        
        legend_labels_title = ctk.CTkLabel(
            legend_labels_frame,
            text="범례 이름 설정:",
            font=self.controller.body_font
        )
        legend_labels_title.pack(anchor="w", pady=(0, 10))
        
        # 현재 그래프의 범례 항목 수집
        current_legend_items = []
        if hasattr(self.controller, 'current_legend_items'):
            current_legend_items = self.controller.current_legend_items
        else:
            # 그래프가 그려지지 않았거나 범례 항목이 없는 경우
            current_legend_items = []
        
        # 범례 이름 및 색상 입력 필드들
        legend_entries = {}
        legend_color_vars = {}
        if current_legend_items:
            for original_label in current_legend_items:
                entry_frame = ctk.CTkFrame(legend_labels_frame, fg_color="transparent")
                entry_frame.pack(fill="x", pady=(0, 5))
                
                label_name = ctk.CTkLabel(
                    entry_frame,
                    text=f"{original_label}:",
                    font=self.controller.body_font,
                    width=120,
                    anchor="w"
                )
                label_name.pack(side="left", padx=(0, 10))
                
                # 사용자 정의 이름 입력 필드
                custom_name_var = tk.StringVar()
                # 기존에 설정된 이름이 있으면 사용, 없으면 원본 이름 사용
                if original_label in self.controller.legend_labels:
                    custom_name_var.set(self.controller.legend_labels[original_label])
                else:
                    custom_name_var.set(original_label)
                
                name_entry = ctk.CTkEntry(
                    entry_frame,
                    textvariable=custom_name_var,
                    font=self.controller.body_font,
                    width=200
                )
                name_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
                
                # 색상 선택 버튼
                color_var = tk.StringVar()
                # 기존에 설정된 색상이 있으면 사용
                if original_label in self.controller.legend_colors:
                    color_var.set(self.controller.legend_colors[original_label])
                else:
                    color_var.set("")  # 기본값 (자동 색상)
                
                def choose_color(label=original_label, var=color_var):
                    """색상 선택 함수"""
                    from tkinter import colorchooser
                    color = colorchooser.askcolor(title=f"{label} 색상 선택")
                    if color[1]:  # 사용자가 색상을 선택한 경우
                        var.set(color[1])
                        # 버튼 색상 업데이트
                        color_button.configure(fg_color=color[1], hover_color=color[1])
                
                # 현재 색상으로 버튼 생성
                current_color = color_var.get() if color_var.get() else "#2563eb"
                color_button = ctk.CTkButton(
                    entry_frame,
                    text="색상",
                    command=lambda: choose_color(original_label, color_var),
                    font=self.controller.body_font,
                    width=80,
                    height=28,
                    fg_color=current_color,
                    hover_color=current_color
                )
                color_button.pack(side="right")
                
                legend_entries[original_label] = custom_name_var
                legend_color_vars[original_label] = color_var
        else:
            no_items_label = ctk.CTkLabel(
                legend_labels_frame,
                text="범례 항목이 없습니다. 그래프를 먼저 그려주세요.",
                font=self.controller.caption_font,
                text_color="gray"
            )
            no_items_label.pack(anchor="w", pady=(0, 10))
        
        # 버튼 프레임
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=(10, 0))
        
        def apply_settings():
            """설정 적용"""
            # 범례 이름 저장
            for original_label, custom_name_var in legend_entries.items():
                custom_name = custom_name_var.get().strip()
                if custom_name:
                    self.controller.legend_labels[original_label] = custom_name
                elif original_label in self.controller.legend_labels:
                    # 빈 문자열이면 원본 이름으로 복원
                    del self.controller.legend_labels[original_label]
            
            # 범례 색상 저장
            for original_label, color_var in legend_color_vars.items():
                color_value = color_var.get().strip()
                if color_value:
                    self.controller.legend_colors[original_label] = color_value
                elif original_label in self.controller.legend_colors:
                    # 빈 문자열이면 기본 색상으로 복원
                    del self.controller.legend_colors[original_label]
            
            if hasattr(self.controller, 'plot'):
                try:
                    self.controller.plot()
                except Exception:
                    pass
            dialog.destroy()
        
        def cancel_settings():
            """설정 취소"""
            dialog.destroy()
        
        apply_button = ctk.CTkButton(
            button_frame,
            text="적용",
            command=apply_settings,
            font=self.controller.body_font,
            width=100,
            fg_color="#2563eb",
            hover_color="#1d4ed8"
        )
        apply_button.pack(side="right", padx=(5, 0))
        
        cancel_button = ctk.CTkButton(
            button_frame,
            text="취소",
            command=cancel_settings,
            font=self.controller.body_font,
            width=100,
            fg_color="gray",
            hover_color="#4b5563"
        )
        cancel_button.pack(side="right")