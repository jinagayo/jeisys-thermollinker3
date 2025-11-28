import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from ui.styles.fonts import fonts
from ui.plots.plot_distribution_m import PlotDistributionMultiple

class PlotDistribution:
    """
    분포도 분석 그래프를 그리는 클래스 (단일 + 다중 모드 공통 엔트리)
    """
    
    def plot_distribution(self, controller, canvas, fig, ax):
        """
        분포도 그래프를 그리는 메서드
        
        Args:
            controller: MainWindow 객체 (Plot을 상속받음)
            canvas: FigureCanvasTkAgg 객체
            fig: Figure 객체
            ax: Axes 객체 (plot.py에서 이미 생성됨)
        """
        # 폰트 설정
        fonts()
        self.controller = controller

        # 제목 표시 여부
        show_title = True
        if hasattr(controller, 'show_title'):
            show_title = controller.show_title.get()

        # ------------------------------------------------------------------
        # 0) Analyzer / 모드 / 데이터 존재 여부 확인
        # ------------------------------------------------------------------
        distribution_analyzer = getattr(controller, "distribution_analyzer", None)
        if distribution_analyzer is None:
            ax.set_xlabel("x좌표 (mm)", fontsize=12)
            ax.set_ylabel("온도 (℃)", fontsize=12)
            if show_title:
                ax.set_title("데이터를 로드해주세요", fontsize=14)
            canvas.draw()
            return

        mode = controller.selected_mode.get() if hasattr(controller, "selected_mode") else "distribution_single"
        is_multiple_mode = (
            mode == "distribution_multiple"
            and bool(distribution_analyzer.multiple_data)
        )

        # 단일/다중 공통으로 사용할 "기준 데이터프레임" (단일 또는 다중의 첫 번째 파일)
        if is_multiple_mode:
            # multiple_data는 list[pd.DataFrame]
            base_list = distribution_analyzer.multiple_data
            if not base_list:
                ax.set_xlabel("x좌표 (mm)", fontsize=12)
                ax.set_ylabel("온도 (℃)", fontsize=12)
                if show_title:
                    ax.set_title("데이터를 로드해주세요", fontsize=14)
                canvas.draw()
                return
            base_df = base_list[0]
        else:
            base_df = distribution_analyzer.single_data

        if base_df is None or base_df.empty:
            ax.set_xlabel("x좌표 (mm)", fontsize=12)
            ax.set_ylabel("온도 (℃)", fontsize=12)
            if show_title:
                ax.set_title("데이터를 로드해주세요", fontsize=14)
            canvas.draw()
            return

        # x좌표 컬럼 확인
        if "x좌표" not in base_df.columns:
            ax.set_xlabel("x좌표 (mm)", fontsize=12)
            ax.set_ylabel("온도 (℃)", fontsize=12)
            if show_title:
                ax.set_title("온도 분포도 분석", fontsize=14)
            canvas.draw()
            return

        # ------------------------------------------------------------------
        # 1) 중심 0 설정(center_to_zero) 여부
        # ------------------------------------------------------------------
        center_to_zero = False
        if hasattr(controller, 'center_to_zero_var') and controller.center_to_zero_var.get():
            center_to_zero = True
        
        # x좌표 데이터 준비 (원본 데이터)
        x_data_original = pd.to_numeric(base_df["x좌표"], errors="coerce")
        
        # center_to_zero 적용된 x데이터
        if center_to_zero and len(x_data_original) > 0:
            center_value = (x_data_original.max() + x_data_original.min()) / 2
            x_data = x_data_original - center_value
        else:
            x_data = x_data_original

        # ------------------------------------------------------------------
        # 2) x축 범위 설정 (사이드바 값은 "읽기만" 한다)
        # ------------------------------------------------------------------
        try:
            start_x_str = controller.start_x.get()
            end_x_str = controller.end_x.get()
            
            if start_x_str and start_x_str.strip():
                zoom_start_input = float(start_x_str)
            else:
                zoom_start_input = float(x_data_original.min())
            
            if end_x_str and end_x_str.strip():
                zoom_end_input = float(end_x_str)
            else:
                zoom_end_input = float(x_data_original.max())
        except (ValueError, AttributeError, TypeError):
            zoom_start_input = float(x_data_original.min())
            zoom_end_input = float(x_data_original.max())
        
        if pd.isna(zoom_start_input) or pd.isna(zoom_end_input):
            zoom_start_input = float(x_data_original.min())
            zoom_end_input = float(x_data_original.max())
        
        # center_to_zero가 True이면 입력 범위도 변환
        if center_to_zero and len(x_data_original) > 0:
            center_value = (x_data_original.max() + x_data_original.min()) / 2
            zoom_start = zoom_start_input - center_value
            zoom_end = zoom_end_input - center_value
        else:
            zoom_start = zoom_start_input
            zoom_end = zoom_end_input
        
        # 범위 필터링 (변환된 x_data 기준)
        mask = (x_data >= zoom_start) & (x_data <= zoom_end)
        filtered_x = x_data[mask]
        
        # x축 범위 명시적으로 설정
        ax.set_xlim(zoom_start, zoom_end)

        # ------------------------------------------------------------------
        # 3) ΔT / 온도 모드 판별
        # ------------------------------------------------------------------
        is_delta_t_mode = (
            is_multiple_mode and
            hasattr(controller, 'delta_t_mode_var') and controller.delta_t_mode_var.get() and
            hasattr(controller, 'temperature_mode_var') and not controller.temperature_mode_var.get()
        )

        # 직전 호출에서 ΔT 모드였는지 여부 (없으면 False)
        prev_is_delta_t_mode = getattr(controller, 'prev_is_delta_t_mode', False)
        controller.prev_is_delta_t_mode = is_delta_t_mode

        # y축을 사용자가 직접 설정했는지 여부
        user_y_given = False
        try:
            # "ΔT 모드로 처음 전환된 경우"에는 기존 온도 y범위를 무시하고
            # 아래에서 ΔT 데이터 기준으로 자동 y축을 맞출 것이므로 여기서는 건너뜀.
            if not (is_delta_t_mode and not prev_is_delta_t_mode):
                if hasattr(controller, 'start_y') and hasattr(controller, 'end_y'):
                    start_y_str = controller.start_y.get()
                    end_y_str = controller.end_y.get()
                    if start_y_str and start_y_str.strip() and end_y_str and end_y_str.strip():
                        y_min = float(start_y_str)
                        y_max = float(end_y_str)
                        if not (pd.isna(y_min) or pd.isna(y_max)):
                            ax.set_ylim(y_min, y_max)
                            user_y_given = True
        except (ValueError, AttributeError, TypeError):
            user_y_given = False
        
        # ------------------------------------------------------------------
        # 4) 그릴 온도 컬럼 선택 (체크박스 / analyzer 기준)
        # ------------------------------------------------------------------
        selected_temp_cols = []
        if hasattr(controller, "temp_vars") and controller.temp_vars:
            selected_temp_cols = [col for col, var in controller.temp_vars.items() if var.get()]
        
        # temp_vars가 없거나 선택된 컬럼이 없으면 analyzer 기준으로 첫 번째 컬럼 선택
        if not selected_temp_cols:
            # DistributionAnalyzer.temperature_columns 또는 single_holder.y_cols 사용
            temp_cols_source = []
            if getattr(distribution_analyzer, "temperature_columns", None):
                temp_cols_source = distribution_analyzer.temperature_columns
            else:
                holder = distribution_analyzer.single_holder
                if getattr(holder, "y_cols", None):
                    temp_cols_source = holder.y_cols

            if temp_cols_source:
                selected_temp_cols = [temp_cols_source[0]]
            else:
                ax.set_xlabel("x좌표 (mm)", fontsize=12)
                ax.set_ylabel("온도 (℃)", fontsize=12)
                if show_title:
                    ax.set_title("온도 분포도 분석", fontsize=14)
                canvas.draw()
                return
        
        # 축 기본 설정
        ax.set_xlabel("x좌표 (mm)", fontsize=12)
        if is_delta_t_mode:
            ax.set_ylabel("ΔT (℃)", fontsize=12)
        else:
            ax.set_ylabel("온도 (℃)", fontsize=12)

        # 그래프 제목 설정
        if show_title:
            if hasattr(controller, 'graph_title') and controller.graph_title.get().strip():
                graph_title = controller.graph_title.get().strip()
            else:
                graph_title = "온도 분포도 분석 (x축-온도)"
            ax.set_title(graph_title, fontsize=14)
        
        # 그리드 설정
        if hasattr(controller, "show_grid") and controller.show_grid.get():
            ax.grid(True, alpha=0.2, linestyle='-', linewidth=0.5, color='gray')
        else:
            ax.grid(False)
        
        ax.set_facecolor('white')
        fig.patch.set_facecolor('white')
        
        # ------------------------------------------------------------------
        # 5) 실제 그래프 그리기
        #   - 다중 모드는 PlotDistributionMultiple에게 위임
        #   - 단일 모드는 여기에서 직접 그림
        # ------------------------------------------------------------------
        all_plotted_x_values = []
        all_plotted_y_values = []
        legend_items = []
        
        if selected_temp_cols:
            if is_multiple_mode:
                # 다중 파일 모드는 별도 클래스로 위임
                plot_distribution_multiple = PlotDistributionMultiple()
                all_plotted_x_values, all_plotted_y_values = plot_distribution_multiple.plot_distribution_multiple(
                    controller, canvas, fig, ax,
                    center_to_zero, zoom_start, zoom_end,
                    x_data_original, filtered_x, mask,
                    selected_temp_cols, show_title, user_y_given
                )
                # 범례 항목은 plot_distribution_multiple에서 설정한다고 가정
                if hasattr(controller, 'current_legend_items'):
                    legend_items = controller.current_legend_items
            else:
                # 단일 파일 모드: base_df에서 그리기
                colors = plt.cm.tab10(range(len(selected_temp_cols)))
                if len(selected_temp_cols) == 1:
                    colors = ['#2563eb']
                
                for idx, temp_col in enumerate(selected_temp_cols):
                    if temp_col not in base_df.columns:
                        continue
                    
                    temp_data = pd.to_numeric(base_df[temp_col], errors="coerce")
                    filtered_temp = temp_data[mask]
                    
                    valid_mask = ~(filtered_x.isna() | filtered_temp.isna())
                    if valid_mask.sum() > 0:
                        plotted_x = filtered_x[valid_mask]
                        all_plotted_x_values.extend(plotted_x.tolist())

                        y_valid = filtered_temp[valid_mask]
                        all_plotted_y_values.extend(y_valid.tolist())
                        
                        original_label = str(temp_col)
                        if hasattr(controller, 'legend_labels') and original_label in controller.legend_labels:
                            label = controller.legend_labels[original_label]
                        else:
                            label = original_label
                        
                        if original_label not in legend_items:
                            legend_items.append(original_label)
                        
                        # 사용자 지정 색상
                        if hasattr(controller, 'legend_colors') and original_label in controller.legend_colors:
                            current_color = controller.legend_colors[original_label]
                        else:
                            current_color = colors[idx % len(colors)]
                        
                        ax.plot(
                            plotted_x,
                            filtered_temp[valid_mask],
                            label=label,
                            linewidth=2.5,
                            marker='o',
                            markersize=2,
                            markerfacecolor=current_color,
                            markeredgecolor=current_color,
                            markeredgewidth=0.5,
                            alpha=0.9,
                            color=current_color,
                            antialiased=True
                        )
        
        # 단일 파일 모드일 때만 범례 항목 목록 저장
        if not is_multiple_mode:
            controller.current_legend_items = legend_items
        
        # 범례 표시
        if selected_temp_cols:
            if hasattr(controller, 'show_legend') and controller.show_legend.get():
                legend_loc = 'best'
                if hasattr(controller, 'legend_location'):
                    legend_loc = controller.legend_location.get()
                ax.legend(loc=legend_loc, fontsize=9)
        
        # ------------------------------------------------------------------
        # 6) 전극 표시 (기존 로직 유지, base_df 대신 x좌표 기준)
        # ------------------------------------------------------------------
        if (hasattr(controller, 'show_electrode_var') and controller.show_electrode_var.get() and
            hasattr(controller, 'electrodes') and controller.electrodes):
            
            y_lim = ax.get_ylim()
            y_min_plot, y_max_plot = y_lim
            
            electrode_y_bottom = y_max_plot
            electrode_height = (y_max_plot - y_min_plot) * 0.04
            
            electrode_x_min = None
            electrode_x_max = None
            
            for i, electrode in enumerate(controller.electrodes):
                length = electrode.get('length', 0.0)
                position = electrode.get('position', 0.0)
                
                if length > 0:
                    if position >= 0:
                        x_start = float(position)
                        x_end = x_start + length
                    else:
                        x_end = float(position)
                        x_start = x_end - length
                    
                    if electrode_x_min is None or x_start < electrode_x_min:
                        electrode_x_min = x_start
                    if electrode_x_max is None or x_end > electrode_x_max:
                        electrode_x_max = x_end
                    
                    rect = Rectangle(
                        (x_start, electrode_y_bottom - electrode_height),
                        length,
                        electrode_height,
                        linewidth=1.5,
                        edgecolor='gray',
                        facecolor='gray',
                        alpha=0.5,
                        zorder=10
                    )
                    ax.add_patch(rect)
        
        # ------------------------------------------------------------------
        # 7) center_to_zero 시 x축 대칭 처리
        # ------------------------------------------------------------------
        if center_to_zero:
            if len(filtered_x) > 0:
                valid_x = filtered_x.dropna()
                if len(valid_x) > 0:
                    x_min = float(valid_x.min())
                    x_max = float(valid_x.max())
                else:
                    x_min = 0.0
                    x_max = 0.0
            else:
                x_min = 0.0
                x_max = 0.0
            
            if (hasattr(controller, 'show_electrode_var') and controller.show_electrode_var.get() and
                hasattr(controller, 'electrodes') and controller.electrodes):
                if len(x_data_original) > 0:
                    center_value = (x_data_original.max() + x_data_original.min()) / 2
                    for electrode in controller.electrodes:
                        length = electrode.get('length', 0.0)
                        position = electrode.get('position', 0.0)
                        if length > 0:
                            if position >= 0:
                                electrode_start = float(position) - center_value
                                electrode_end = electrode_start + length
                            else:
                                electrode_end = float(position) - center_value
                                electrode_start = electrode_end - length
                            x_min = min(x_min, electrode_start)
                            x_max = max(x_max, electrode_end)
            
            try:
                user_start_x_str = controller.start_x.get()
                user_end_x_str = controller.end_x.get()
                
                user_range_is_default = False
                if user_start_x_str and user_end_x_str:
                    try:
                        user_start_x = float(user_start_x_str)
                        user_end_x = float(user_end_x_str)
                        if user_start_x == 0.0 and user_end_x == 100.0:
                            user_range_is_default = True
                    except (ValueError, AttributeError):
                        user_range_is_default = True
                else:
                    user_range_is_default = True
                
                if user_range_is_default:
                    max_abs = max(abs(x_min), abs(x_max))
                    if max_abs > 0:
                        margin = max_abs * 0.05
                        ax.set_xlim(-max_abs - margin, max_abs + margin)
            except Exception:
                max_abs = max(abs(x_min), abs(x_max))
                if max_abs > 0:
                    margin = max_abs * 0.05
                    ax.set_xlim(-max_abs - margin, max_abs + margin)
        
        # ------------------------------------------------------------------
        # 8) 그래프 업데이트 + center_to_zero 표시용 값 업데이트
        # ------------------------------------------------------------------
        canvas.draw()
        
        # center_to_zero 모드일 때, 실제 x축 범위를 사이드바 표시용 변수에만 반영
        if center_to_zero:
            try:
                actual_xlim = ax.get_xlim()
                actual_x_min = actual_xlim[0]
                actual_x_max = actual_xlim[1]
                
                if hasattr(controller, 'start_x_display') and hasattr(controller, 'end_x_display'):
                    controller.start_x_display.set(str(actual_x_min))
                    controller.end_x_display.set(str(actual_x_max))
            except Exception:
                pass
