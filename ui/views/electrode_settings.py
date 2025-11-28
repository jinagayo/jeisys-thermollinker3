import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox

class ElectrodeSettingsWindow:
    """전극 위치 설정 창 클래스"""
    
    def __init__(self, parent, controller):
        """
        Args:
            parent: 부모 윈도우 (메인 윈도우)
            controller: MainWindow 객체
        """
        self.parent = parent
        self.controller = controller
        self.window = None
        self.electrode_entries_frame = None
        self.electrode_entries = []  # 각 전극의 입력란들을 저장
        
        # controller에 전극 관련 변수 초기화
        if not hasattr(self.controller, "electrode_count_var"):
            self.controller.electrode_count_var = tk.IntVar(value=0)
        if not hasattr(self.controller, "electrodes"):
            self.controller.electrodes = []  # [{length: float, position: float}, ...]
    
    def open(self):
        """전극 위치 설정 창 열기"""
        # 이미 창이 열려있으면 포커스만 이동
        if self.window is not None and self.window.winfo_exists():
            self.window.lift()
            self.window.focus()
            return
        
        # 새 창 생성
        self.window = ctk.CTkToplevel(self.parent)
        self.window.title("전극 위치 설정")
        self.window.geometry("500x500")
        self.window.resizable(True, True)
        
        # 부모 윈도우와 연결하여 항상 앞에 표시되도록 설정
        self.window.transient(self.parent)
        
        # 창을 최상위로 올리고 포커스 설정
        self.window.lift()
        self.window.focus_force()
        
        # 창이 닫힐 때 참조 제거
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        
        # 메인 프레임 (스크롤 가능)
        main_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 전극 개수 입력
        count_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        count_frame.pack(fill="x", pady=(0, 15))
        
        count_label = ctk.CTkLabel(
            count_frame,
            text="전극 개수:",
            font=self.controller.body_font,
            width=120
        )
        count_label.pack(side="left", padx=(0, 10))
        
        # 전극 개수는 StringVar로 변경하여 빈 값 처리
        if not hasattr(self.controller, "electrode_count_str_var"):
            self.controller.electrode_count_str_var = tk.StringVar(value="0")
        
        count_entry = ctk.CTkEntry(
            count_frame,
            textvariable=self.controller.electrode_count_str_var,
            width=100,
            font=self.controller.body_font
        )
        count_entry.pack(side="left", padx=(0, 10))
        
        # 전극 개수 적용 버튼
        update_button = ctk.CTkButton(
            count_frame,
            text="적용",
            command=self.update_electrode_entries,
            font=self.controller.body_font,
            width=80,
            height=30
        )
        update_button.pack(side="left")
        
        # 전극 입력란을 담을 스크롤 가능한 프레임
        scrollable_frame = ctk.CTkScrollableFrame(main_frame, fg_color="transparent")
        scrollable_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        self.electrode_entries_frame = scrollable_frame
        self.electrode_entries = []
        
        # 전극 개수에 따라 입력란 생성
        self.update_electrode_entries()
        
        # 버튼 프레임
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x")
        
        # 적용 버튼
        apply_button = ctk.CTkButton(
            button_frame,
            text="적용",
            command=self.apply_settings,
            font=self.controller.body_font,
            width=100,
            height=35
        )
        apply_button.pack(side="right", padx=(10, 0))
        
        # 취소 버튼
        cancel_button = ctk.CTkButton(
            button_frame,
            text="취소",
            command=self.close,
            font=self.controller.body_font,
            width=100,
            height=35,
            fg_color="gray",
            hover_color="darkgray"
        )
        cancel_button.pack(side="right")
    
    def update_electrode_entries(self):
        """전극 개수에 따라 입력란 동적 생성"""
        # 기존 입력란 제거 (프레임만 destroy)
        for entry_group in self.electrode_entries:
            if 'frame' in entry_group and entry_group['frame'] is not None:
                entry_group['frame'].destroy()
        self.electrode_entries.clear()
        
        try:
            # 빈 값 처리
            count_value = self.controller.electrode_count_str_var.get().strip()
            if count_value == "" or count_value is None:
                electrode_count = 0
                self.controller.electrode_count_str_var.set("0")
            else:
                electrode_count = int(count_value)
            
            if electrode_count < 0:
                electrode_count = 0
                self.controller.electrode_count_str_var.set("0")
            
            # IntVar도 업데이트 (호환성 유지)
            self.controller.electrode_count_var.set(electrode_count)
            
            # 전극 개수만큼 입력란 생성
            for i in range(electrode_count):
                # 각 전극을 위한 프레임
                electrode_frame = ctk.CTkFrame(self.electrode_entries_frame, fg_color="transparent")
                electrode_frame.pack(fill="x", pady=(0, 10))
                
                # 전극 번호 레이블
                electrode_label = ctk.CTkLabel(
                    electrode_frame,
                    text=f"전극 {i+1}:",
                    font=self.controller.body_font,
                    width=80
                )
                electrode_label.pack(side="left", padx=(0, 10))
                
                # 길이 입력
                length_label = ctk.CTkLabel(
                    electrode_frame,
                    text="길이(mm):",
                    font=self.controller.body_font,
                    width=80
                )
                length_label.pack(side="left", padx=(0, 5))
                
                length_var = tk.StringVar()  # StringVar로 변경하여 빈 값 처리 용이하게
                # 기존 데이터가 있으면 불러오기
                if i < len(self.controller.electrodes):
                    length_value = self.controller.electrodes[i].get('length', 0.0)
                    length_var.set(str(length_value) if length_value != 0.0 else "")
                else:
                    length_var.set("")
                
                length_entry = ctk.CTkEntry(
                    electrode_frame,
                    textvariable=length_var,
                    width=100,
                    font=self.controller.body_font
                )
                length_entry.pack(side="left", padx=(0, 15))
                
                # 중심으로부터의 위치 입력
                position_label = ctk.CTkLabel(
                    electrode_frame,
                    text="중심 위치(mm):",
                    font=self.controller.body_font,
                    width=100
                )
                position_label.pack(side="left", padx=(0, 5))
                
                position_var = tk.StringVar()  # StringVar로 변경하여 빈 값 처리 용이하게
                # 기존 데이터가 있으면 불러오기
                if i < len(self.controller.electrodes):
                    position_value = self.controller.electrodes[i].get('position', 0.0)
                    position_var.set(str(position_value) if position_value != 0.0 else "")
                else:
                    position_var.set("")
                
                position_entry = ctk.CTkEntry(
                    electrode_frame,
                    textvariable=position_var,
                    width=100,
                    font=self.controller.body_font
                )
                position_entry.pack(side="left")
                
                # 입력란들을 딕셔너리로 저장
                self.electrode_entries.append({
                    'length_var': length_var,
                    'position_var': position_var,
                    'frame': electrode_frame
                })
        
        except ValueError:
            messagebox.showerror("오류", "전극 개수는 정수로 입력해주세요.")
            self.controller.electrode_count_var.set(0)
    
    def apply_settings(self):
        """전극 설정 적용 및 그래프 업데이트"""
        try:
            # 전극 개수 확인
            electrode_count = int(self.controller.electrode_count_var.get())
            if electrode_count < 0:
                raise ValueError("전극 개수는 0 이상이어야 합니다.")
            
            # 각 전극의 데이터 수집
            electrodes_data = []
            for i, entry_group in enumerate(self.electrode_entries):
                try:
                    length_str = entry_group['length_var'].get().strip()
                    position_str = entry_group['position_var'].get().strip()
                    
                    # 빈 값 처리
                    if length_str == "":
                        length = 0.0
                    else:
                        length = float(length_str)
                    
                    if position_str == "":
                        position = 0.0
                    else:
                        position = float(position_str)
                    
                    electrodes_data.append({
                        'length': length,
                        'position': position
                    })
                except ValueError:
                    messagebox.showerror("오류", f"전극 {i+1}의 값이 올바르지 않습니다. 숫자를 입력해주세요.")
                    return
            
            # controller에 저장
            self.controller.electrodes = electrodes_data
            
            # 그래프 업데이트
            if hasattr(self.controller, 'plot'):
                self.controller.plot()
            
            # 창 닫기
            self.close()
        except ValueError as e:
            messagebox.showerror("오류", f"올바른 숫자 값을 입력해주세요.\n{str(e)}")
        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("오류", f"전극 설정 적용 중 오류가 발생했습니다.\n{str(e)}")
    
    def close(self):
        """전극 위치 설정 창 닫기"""
        if self.window is not None:
            self.window.destroy()
            self.window = None
    
    def is_open(self):
        """창이 열려있는지 확인"""
        return self.window is not None and self.window.winfo_exists()

