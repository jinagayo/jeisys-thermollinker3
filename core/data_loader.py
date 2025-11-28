import tkinter as tk    # 파이썬 전용 GUI 라이브러리
import tkinter.messagebox as messagebox
from core.trend import TrendAnalyzer
from core.distribution import DistributionAnalyzer

class DataLoader:

    # 데이터 로드 버튼 클릭 시 실행되는 메서드
    def load_data(self, controller):
        self.controller = controller
        mode = self.controller.selected_mode.get()
        
        #------------------------------------------------
        # Trend 모드
        #------------------------------------------------
        if mode == "trend":
            filename = self.controller.excel_file.get()
            if not filename:
                messagebox.showerror("Error", "Excel 파일을 선택해주세요!")
                return

            # 1) TrendAnalyzer 인스턴스를 controller에 저장
            if not hasattr(self.controller, 'trend_analyzer'):
                self.controller.trend_analyzer = TrendAnalyzer()

            trend_analyzer = self.controller.trend_analyzer

            try:
                # 2) analyzer에 파일 경로 넘김
                trend_analyzer.load_trend_data(filename)
            except Exception as e:
                messagebox.showerror("Error", f"트렌드 데이터 로드 실패: {str(e)}")
                return

            # 3) analyzer 결과를 GUI 변수에 반영
            zoom_start, zoom_end = trend_analyzer.zoom_range
            y_min, y_max = trend_analyzer.y_range

            if zoom_start is not None and zoom_end is not None:
                try:
                    self.controller.start_x.set(str(zoom_start))
                    self.controller.end_x.set(str(zoom_end))
                except Exception:
                    self.controller.start_x = tk.StringVar(value=str(zoom_start))
                    self.controller.end_x = tk.StringVar(value=str(zoom_end))

            if y_min is not None and y_max is not None:
                try:
                    self.controller.start_y.set(str(y_min))
                    self.controller.end_y.set(str(y_max))
                except Exception:
                    self.controller.start_y = tk.StringVar(value=str(y_min))
                    self.controller.end_y = tk.StringVar(value=str(y_max))


            # 4) 사이드바/그래프 갱신 & 메시지 (gui 담당)
            try:
                if hasattr(self.controller, "sidebar") and hasattr(self.controller.sidebar, "render_sidebar_by_mode"):
                    self.controller.after_idle(self.controller.sidebar.render_sidebar_by_mode)
                if hasattr(self.controller, "plot"):
                    self.controller.after_idle(lambda: self.controller.plot()) 
            except Exception:
                import traceback
                traceback.print_exc()

            num_rows = len(trend_analyzer.data_holder.data) if trend_analyzer.data_holder.data is not None else 0

            if zoom_start is not None and zoom_end is not None:
                messagebox.showinfo(
                    "데이터 로드 완료",
                    (
                        f"데이터를 성공적으로 로드했습니다. \n"
                        f"행 수 : {num_rows}개\n"
                        f"자동 범위 : {zoom_start:.2f} ~ {zoom_end:.2f}"
                    ),
                )
            else:
                    messagebox.showinfo(
                        "데이터 로드 완료",
                        f"데이터를 성공적으로 로드했습니다. \n 행 수: : {num_rows}개"
                    )
        #------------------------------------------------
        # Distribution_Single 모드
        #------------------------------------------------
        elif mode == "distribution_single":
            filename = self.controller.excel_file.get()
            if not filename:
                messagebox.showerror("Error", "Excel 파일을 선택해주세요!")
                return
            
            # DistributionAnalyzer 인스턴스 준비
            if not hasattr(self.controller, 'distribution_analyzer'):
                self.controller.distribution_analyzer = DistributionAnalyzer()

            analyzer : DistributionAnalyzer = self.controller.distribution_analyzer

            # mm.px 값 읽어서 숫자로 (없으면 None)
            mm_value = self.controller.mm_value_var.get() if hasattr(self.controller, "mm_value_var") else None
            px_value = self.controller.px_value_var.get() if hasattr(self.controller, "px_value_var") else None

            try:
                analyzer.load_single(filename, mm_value=mm_value, px_value=px_value)
            except Exception as e:
                messagebox.showerror("Error", f"온도 분포도 데이터 로드 실패: {str(e)}")
                return

            # analyzer 결과를 GUI 변수에 반영
            # 단일 데이터프레임
            self.controller.data = analyzer.single_data
            # 온도 컬럼
            self.controller.temperature_columns = analyzer.temperature_columns
            self.controller.y_labels = analyzer.temperature_columns

            # y 범위
            y_min, y_max = analyzer.y_range_single
            if y_min is not None and y_max is not None:
                try:
                    self.controller.start_y.set(str(y_min))
                    self.controller.end_y.set(str(y_max))
                except Exception:
                    self.controller.start_y = tk.StringVar(value=str(y_min))
                    self.controller.end_y = tk.StringVar(value=str(y_max))

            # 사이드바/그래프 갱신
            try:
                if hasattr(self.controller, "sidebar") and hasattr(self.controller.sidebar, "render_sidebar_by_mode"):
                    self.controller.after_idle(self.controller.sidebar.render_sidebar_by_mode)
                if hasattr(self.controller, "plot"):
                    self.controller.after_idle(lambda: self.controller.plot())
            except Exception:
                import traceback
                traceback.print_exc()

            
            num_rows = len(analyzer.single_data) if analyzer.single_data is not None else 0

            messagebox.showinfo(
                "데이터 로드 완료",
                (
                    f"데이터를 성공적으로 로드했습니다. \n"
                    f"행 수 : {num_rows}개"
                ),
            )
        #------------------------------------------------
        # Distribution_Multiple 모드
        #------------------------------------------------
        elif mode == "distribution_multiple":
            filenames = self.controller.excel_files if hasattr(self.controller, 'excel_files') else []
            if not filenames:
                messagebox.showerror("Error", "Excel 파일들을 먼저 선택해주세요!")
                return
            
            # DistributionAnalyzer 인스턴스 준비
            if not hasattr(self.controller, 'distribution_analyzer'):
                self.controller.distribution_analyzer = DistributionAnalyzer()

            analyzer : DistributionAnalyzer = self.controller.distribution_analyzer

            mm_value = self.controller.mm_value_var.get() if hasattr(self.controller, "mm_value_var") else None
            px_value = self.controller.px_value_var.get() if hasattr(self.controller, "px_value_var") else None

            try:
                analyzer.load_multiple(filenames, mm_value=mm_value, px_value=px_value)
            except Exception as e:
                messagebox.showerror("Error", f"온도 분포도 데이터 로드 실패: {str(e)}")
                return

            # analyzer 결과를 GUI 변수에 반영
            # 다중 데이터프레임 리스트
            self.controller.data_multiple = analyzer.multiple_data

            # 첫 번째 파일 데이터를 기본 data로 써야 하는 경우
            if analyzer.multiple_data:
                self.controller.data = analyzer.multiple_data[0]

            # 공통 온도 컬럼
            self.controller.temperature_columns = analyzer.temperature_columns
            self.controller.y_labels = analyzer.temperature_columns

            # y 범위
            y_min, y_max = analyzer.y_range_multiple
            if y_min is not None and y_max is not None:
                try:
                    self.controller.start_y.set(str(y_min))
                    self.controller.end_y.set(str(y_max))
                except Exception:
                    self.controller.start_y = tk.StringVar(value=str(y_min))
                    self.controller.end_y = tk.StringVar(value=str(y_max))

            # 사이드바/그래프 갱신
            try:
                if hasattr(self.controller, "sidebar") and hasattr(self.controller.sidebar, "render_sidebar_by_mode"):
                    self.controller.after_idle(self.controller.sidebar.render_sidebar_by_mode)
                if hasattr(self.controller, "plot"):
                    self.controller.after_idle(lambda: self.controller.plot())

            except Exception:
                import traceback
                traceback.print_exc()

            num_rows = sum(len(df) for df in analyzer.multiple_data) if analyzer.multiple_data else 0

            messagebox.showinfo(
                "데이터 로드 완료",
                (
                    f"데이터를 성공적으로 로드했습니다. \n"
                    f"총 행 수 : {num_rows}개\n"
                    f"파일 개수: {len(analyzer.multiple_data)}개"
                )
            )