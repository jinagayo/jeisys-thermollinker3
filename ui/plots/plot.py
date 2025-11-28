from matplotlib.figure import Figure   # Figure -> 전체 그림(캔버스)을 그릴 수 있는 객체 
# FigureCanvasTkAgg : Figure를 Tkinter 위젯으로 변환하는 클래스
# Figure를 Tkinter 위젯으로 감싸서(변환해서) Tkinter 윈도우 안에 그래프를 그릴 수 있게 해줌
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from ui.plots.plot_trend import PlotTrend
from ui.plots.plot_distribution import PlotDistribution
from ui.plots.plot_distribution_m import PlotDistributionMultiple


class Plot:
    def plot(self):
        mode = self.selected_mode.get()

        #------------------------------------------------
        # 1) 모드별로 "데이터가 있는지"를 Analyzer 기준으로 확인 
        #------------------------------------------------
        if mode == "trend":
            trend_analyzer = getattr(self, "trend_analyzer",None)
            if(
                trend_analyzer is None
                or trend_analyzer.data_holder is None
                or trend_analyzer.data_holder.data.empty
            ):
               return

        elif mode =="distribution_single":
            distribution_analyzer = getattr(self, "distribution_analyzer", None)
            if(
                distribution_analyzer is None
                or distribution_analyzer.single_data is None
                or distribution_analyzer.single_data.empty
            ):
                return
        
        elif mode == "distribution_multiple":
            distribution_analyzer = getattr(self, "distribution_analyzer", None)
            # multiple_data는 list[pd.DataFrame]
            if(
                distribution_analyzer is None
                or not distribution_analyzer.multiple_data  # 빈 리스트
            ):
                return
        else:
            # 정의되지 않은 모드
            return


        #------------------------------------------------
        # 2) 그래프를 그릴 chart_frame 존재 여부 확인
        #------------------------------------------------
        if not hasattr(self, "main_area") or not hasattr(self.main_area, "chart_frame"):
             return 

         #------------------------------------------------
         # 3) Figure / Canvas 생성 또는 재사용
         #------------------------------------------------
        if hasattr(self.main_area, "chart_canvas") and self.main_area.chart_canvas is not None:
            # 기존 캔버스 재사용
            canvas = self.main_area.chart_canvas
            fig = canvas.figure   # Figure 객체 : 전체 그림(캔버스)을 그릴 수 있는 객체 
            fig.clear()   # 기존 그림 싹 지움
        
        else:
            # 새 캔버스 생성
            fig = Figure(figsize=(12, 6), dpi=100)  # figsize: 그래프 크기, dpi: 해상도 
            canvas = FigureCanvasTkAgg(fig, self.main_area.chart_frame)  # FigureCanvasTkAgg : Figure를 Tkinter 위젯으로 변환하는 클래스
            # get_tk_widget() : FigureCanvasTkAgg 객체를 Tkinter 위젯으로 변환하는 메서드
            canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")  
            self.main_area.chart_canvas = canvas

         #------------------------------------------------
         # 4) Axes 생성 후, 모드별 Plot 클래스에 위임
         #------------------------------------------------
        ax = fig.add_subplot(111)    # 111 : 도화지 전체를 차지하는 단일 그래프를 하나

        if mode == "trend":
            plot_trend = PlotTrend()
            plot_trend.plot_trend(self, canvas,fig, ax)

        elif mode == "distribution_single":
            plot_distribution = PlotDistribution()
            plot_distribution.plot_distribution(self, canvas,fig, ax)

        elif mode == "distribution_multiple":
            plot_distribution = PlotDistribution()
            plot_distribution.plot_distribution(self, canvas,fig, ax)

       