import pandas as pd
import matplotlib.pyplot as plt

class PlotTrend:
    """
    트렌드 분석 그래프를 그리는 클래스
    """
    
    def plot_trend(self, controller, canvas, fig, ax):
        """
        트렌드 그래프를 그리는 메서드
        
        Args:
            controller: MainWindow 객체 (Plot을 상속받음)
            canvas: FigureCanvasTkAgg 객체
            fig: Figure 객체
            ax: Axes 객체 (plot.py에서 이미 생성됨)
        """

        #------------------------------------------------
        # 0) Analyzer / Holder 가져오기
        #------------------------------------------------
        trend_analyzer = getattr(controller, "trend_analyzer", None)
        if trend_analyzer is None:
            ax.set_xlabel("시간(sec)", fontsize=12)
            ax.set_ylabel("온도(℃)", fontsize=12)
            graph_title = (
                controller.graph_title.get().strip()   # strip(): 문자열 양쪽의 공백 제거
                if hasattr(controller, graph_title) and controller.graph_title.get().strip()
                else "데이터를 로드해주세요"
            )
            ax.set_title(graph_title, fontsize=14)
            canvas.draw()
            return

        holder = trend_analyzer.data_holder
        df = holder.data

        # 데이터 확인
        if df is None or df.empty:
            ax.set_xlabel("시간(sec)", fontsize=12)
            ax.set_ylabel("온도(℃)", fontsize=12)
            graph_title = (
                controller.graph_title.get().strip()
                if hasattr(controller, graph_title) and controller.graph_title.get().strip()
                else "데이터를 로드해주세요"
            )
            ax.set_title(graph_title, fontsize=14)
            canvas.draw()
            return

        # x-축 라벨 확인 
        x_label = getattr(holder, "x_label", None)
        if x_label is None:
            ax.set_xlabel("시간(sec)", fontsize=12)
            ax.set_ylabel("온도(℃)", fontsize=12)
            graph_title = (
                controller.graph_title.get().strip()
                if hasattr(controller, "graph_title") and controller.graph_title.get().strip()
                else "시간-온도 트렌드 분석"
            )
            ax.set_title(graph_title, fontsize=14)
            canvas.draw()
            return
            
        #------------------------------------------------
        # 1) 시간 데이터 준비
        #------------------------------------------------
        # ExcelDataHolder에 x_data가 있으면 우선 사용
        time_data = getattr(holder, "x_data", None)
        if time_data is None:
            # x_data가 없으면 df[x_label] 사용
            if x_label not in df.columns:
                ax.set_xlabel(str(x_label), fontsize=12)
                ax.set_ylabel("온도 (℃)", fontsize=12)
                graph_title = (
                    controller.graph_title.get().strip()
                    if hasattr(controller, "graph_title") and controller.graph_title.get().strip()
                    else "시간-온도 트렌드 분석"
                )
                ax.set_title(graph_title, fontsize=14)
                canvas.draw()
                return
            
            time_data = pd.to_numeric(df[x_label], errors="coerce")
        
        #------------------------------------------------
        # 2) x 범위 설정 (줌)
        #------------------------------------------------
        try:
            start_x_str = controller.start_x.get()
            end_x_str = controller.end_x.get()

            if start_x_str and start_x_str.strip():
                zoom_start = float(start_x_str)
            else:
                zoom_start = float(time_data.min())
            
            if end_x_str and end_x_str.strip():
                zoom_end = float(end_x_str)
            else:
                zoom_end = float(time_data.max())
            
        except (ValueError, AttributeError, TypeError):
            zoom_start = float(time_data.min())
            zoom_end = float(time_data.max())

        if pd.isna(zoom_start) or pd.isna(zoom_end):
            zoom_start = float(time_data.min())
            zoom_end = float(time_data.max())
        
        mask = (time_data >= zoom_start) & (time_data <= zoom_end)
        filtered_time = time_data[mask]
        ax.set_xlim(zoom_start, zoom_end)


        #------------------------------------------------
        # 3) 그래프 타입 확인 (온도/ΔT)
        #------------------------------------------------
        chart_type = getattr(controller, "chart_type", None)
        if chart_type is None:
            chart_type_value = "온도"
        else:
            try:
                chart_type_value = chart_type.get()
            except (AttributeError, TypeError):
                chart_type_value = "온도"

        #------------------------------------------------
        # 4) y축 범위 설정
        #------------------------------------------------
        try:
            y_min = float(controller.start_y.get())
            y_max = float(controller.end_y.get())
            if not (pd.isna(y_min) or pd.isna(y_max)):
                ax.set_ylim(y_min, y_max)
        except (ValueError, AttributeError, TypeError):
            pass

        #------------------------------------------------
        # 5) 그릴 y컬럼 선택 (체크박스 -> temp_vars)
        #------------------------------------------------
        selected_temp_cols = []
        if hasattr(controller, "temp_vars") and controller.temp_vars:
            # 체크박스 선택 상태 확인
            selected_temp_cols = [col for col, var in controller.temp_vars.items() if var.get()]
        
        # temp_vars가 비어있거나 선택된 컬럼이 없으면, holder.y_labels의 첫 번째 컬럼 사용
        holder_y_labels = getattr(holder, "y_labels", [])
        if not selected_temp_cols:
            if holder_y_labels:
                # 첫 번째 온도 컬럼을 기본으로 선택
                selected_temp_cols = [holder_y_labels[0]]
            else:
                # 온도 컬럼이 없으면 축만 표시하고 종료
                ax.set_xlabel(str(x_label), fontsize=12)
                ax.set_ylabel("온도 (℃)", fontsize=12)
                graph_title = (
                    controller.graph_title.get().strip()
                    if hasattr(controller, "graph_title") and controller.graph_title.get().strip()
                    else "시간-온도 트렌드 분석"
                )
                ax.set_title(graph_title, fontsize=14)
                canvas.draw()
                return
        
        #------------------------------------------------
        # 6) 축 라벨 / 제목 / 그리드
        #------------------------------------------------
        if chart_type_value == "ΔT":
           y_axis_label = "ΔT"
           title_suffix = "시간-ΔT 트렌드 분석"    
        else:
           y_axis_label = "온도"
           title_suffix = "시간-온도 트렌드 분석"

        ax.set_xlabel(str(x_label), fontsize=12)
        ax.set_ylabel(y_axis_label, fontsize=12)
       
        if hasattr(controller, 'graph_title') and controller.graph_title.get().strip():
            graph_title = controller.graph_title.get().strip()
        else:
            graph_title = title_suffix
        ax.set_title(graph_title, fontsize=14)

        
        # 그리드
        if hasattr(controller, "show_grid") and controller.show_grid.get():
            ax.grid(True, alpha=0.2, linestyle='-', linewidth=0.5, color='gray')
        else:
            ax.grid(False)
        
        # 배경색 설정 (깔끔한 흰색)
        ax.set_facecolor('white')
        fig.patch.set_facecolor('white')
        
     
        #------------------------------------------------
        # 7) 각 온도 컬럼 그래프 그리기
        #------------------------------------------------
        # ΔT 모드용 변수 초기화
        delta_t_min = float("inf")
        delta_t_max = -float("inf")
        legend_items = []
        
        if selected_temp_cols:
            # 더 깔끔한 색상 팔레트 사용
            colors = plt.cm.tab10(range(len(selected_temp_cols)))   
            if len(selected_temp_cols) == 1:
                colors = ['#2563eb']    # 단일 그래프 : 기본 파란색
            
            for idx, temp_col in enumerate(selected_temp_cols):
                if temp_col not in df.columns:
                    continue

                temp_data = pd.to_numeric(df[temp_col], errors="coerce")
                filtered_temp = temp_data[mask]
                
                # ΔT 모드 -> 초기 온도 기준으로 상대값
                if chart_type_value == "ΔT":
                    initial_temp = None
                    # .notna(): 누락된 값(NaN)이 아닌 값을 찾는 메서드
                    valid_indices = filtered_temp.notna()
                    if valid_indices.any():
                        first_valid_idx = filtered_temp[valid_indices].index[0]
                        initial_temp = filtered_temp.loc[first_valid_idx]
                    
                    if initial_temp is not None and not pd.isna(initial_temp):
                        filtered_temp = filtered_temp - initial_temp
                        
                        valid_delta_t = filtered_temp.dropna()
                        if not valid_delta_t.empty:
                            delta_t_min = min(delta_t_min, float(valid_delta_t.min()))
                            delta_t_max = max(delta_t_max, float(valid_delta_t.max()))

                # 스무딩 여부
                smoothing_enabled = False
                smoothing_factor = 1
                if hasattr(controller, 'smoothing_enabled') and controller.smoothing_enabled.get():
                    smoothing_enabled = True
                    try:
                        smoothing_factor = int(controller.smoothing_factor.get())
                        smoothing_factor = max(1, min(100, smoothing_factor))
                    except(ValueError, TypeError, AttributeError):
                        smoothing_factor = 1

                # 스무딩 적용
                if smoothing_enabled and smoothing_factor > 1:
                    window_size = min(smoothing_factor, len(filtered_temp))
                    if window_size > 1 and len(filtered_temp) > 0:
                       filtered_temp = (
                        filtered_temp
                        .rolling(window=window_size, center=True, min_periods=1)
                        .mean()
                       )

                # 유효 데이터 필터링 
                valid_mask = ~(filtered_time.isna() | filtered_temp.isna())
                if valid_mask.sum() > 0:
                    original_label = str(temp_col)
                    if hasattr(controller, 'legend_labels') and original_label in controller.legend_labels:
                        label = controller.legend_labels[original_label]
                    else:
                        label = original_label

                    if original_label not in legend_items:
                        legend_items.append(original_label)
                    
                    ax.plot(
                        filtered_time[valid_mask],
                        filtered_temp[valid_mask],
                        label=label,
                        linewidth=2.5,
                        marker='o',
                        markersize=2,
                        markerfacecolor=colors[idx % len(colors)],
                        markeredgecolor=colors[idx % len(colors)],
                        markeredgewidth=0.5,
                        alpha=0.9,
                        color=colors[idx % len(colors)],
                        antialiased=True,
                    )

            #------------------------------------------------
            # 8) ΔT 모드일 때 y축 범위 자동 조정 (루프 종료 후)
            #------------------------------------------------
            if chart_type_value == "ΔT" and delta_t_min != float("inf") and delta_t_max != -float("inf"):
                delta_t_range = delta_t_max - delta_t_min
                if delta_t_range > 0:
                    margin = delta_t_range * 0.05
                    ax.set_ylim(delta_t_min - margin, delta_t_max + margin)
                else:
                    if delta_t_max != 0:
                        margin = abs(delta_t_max) * 0.1
                        ax.set_ylim(delta_t_max - margin, delta_t_max + margin)
                    else:
                        ax.set_ylim(delta_t_min, delta_t_max + 1)

            #------------------------------------------------
            # 9) 범례 처리 & 캔버스 갱신
            #------------------------------------------------
            controller.current_legend_items = legend_items

            if selected_temp_cols:
                if hasattr(controller, 'show_legend') and controller.show_legend.get():
                    legend_loc = 'best'
                    if hasattr(controller, 'legend_location'):
                        legend_loc = controller.legend_location.get()
                    ax.legend(loc=legend_loc, fontsize=9)
            
            canvas.draw()