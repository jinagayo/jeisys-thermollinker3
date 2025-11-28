import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from ui.styles.fonts import fonts


class PlotDistributionMultiple:
    """
    분포도 분석 그래프를 그리는 클래스 (다중 파일 모드)
    """

    def plot_distribution_multiple(
        self,
        controller,
        canvas,
        fig,
        ax,
        center_to_zero,
        zoom_start,
        zoom_end,
        x_data_original,
        filtered_x,
        mask,
        selected_temp_cols,
        show_title,
        user_y_given,
    ):
        """
        다중 파일 모드 분포도 그래프를 그리는 메서드

        Args:
            controller: MainWindow 객체 (Plot을 상속받음)
            canvas: FigureCanvasTkAgg 객체
            fig: Figure 객체
            ax: Axes 객체
            center_to_zero: 중심을 0으로 설정 여부
            zoom_start: x축 시작 범위
            zoom_end: x축 끝 범위
            x_data_original: (기준 파일의) 원본 x좌표 데이터
            filtered_x: (기준 파일의) 필터링된 x좌표 데이터
            mask: (기준 파일의) 필터링 마스크
            selected_temp_cols: 선택된 온도 컬럼 리스트
            show_title: 제목 표시 여부
            user_y_given: 사용자가 y축을 수동 설정했는지 여부
        """
        # 폰트 설정
        fonts()

        # ------------------------------------------------------------------
        # 0) Analyzer / 모드 / 데이터 가져오기
        # ------------------------------------------------------------------
        distribution_analyzer = getattr(controller, "distribution_analyzer", None)
        if distribution_analyzer is None:
            return [], []

        mode = controller.selected_mode.get() if hasattr(controller, "selected_mode") else "distribution_multiple"

        # analyzer 기준으로 다중 모드 여부 확인
        data_list = distribution_analyzer.multiple_data
        is_multiple_mode = (mode == "distribution_multiple" and bool(data_list))

        if not is_multiple_mode:
            # 호출이 잘못된 경우
            return [], []

        # ΔT 모드 여부 (여전히 UI 상태는 controller에서)
        is_delta_t_mode = (
            is_multiple_mode
            and hasattr(controller, "delta_t_mode_var") and controller.delta_t_mode_var.get()
            and hasattr(controller, "temperature_mode_var") and not controller.temperature_mode_var.get()
        )

        # 직전 호출에서 ΔT 모드였는지 여부 (없으면 False)
        prev_is_delta_t_mode = getattr(controller, "prev_is_delta_t_mode", False)
        controller.prev_is_delta_t_mode = is_delta_t_mode

        # ------------------------------------------------------------------
        # 1) 기준(reference) 파일 찾기 (ΔT 모드일 때)
        #    - reference_file_var: 기준 파일 basename
        #    - 각 df 안의 "_file_source" 컬럼에서 basename 비교
        # ------------------------------------------------------------------
        reference_data = None
        reference_file_name = None

        if is_delta_t_mode:
            ref_file_name = None
            if hasattr(controller, "reference_file_var") and controller.reference_file_var.get():
                ref_file_name = controller.reference_file_var.get()

            if ref_file_name:
                for i, df in enumerate(data_list):
                    if "_file_source" in df.columns:
                        file_source = df["_file_source"].iloc[0]
                        if isinstance(file_source, str):
                            base = os.path.basename(file_source)
                            if base == ref_file_name:
                                reference_data = df
                                reference_file_name = ref_file_name
                                break

        # ------------------------------------------------------------------
        # 2) 실제 그리기 준비
        # ------------------------------------------------------------------
        all_plotted_x_values = []
        all_plotted_y_values = []
        legend_items = []

        if not selected_temp_cols:
            # 선택된 컬럼이 없다면 바로 종료
            controller.current_legend_items = legend_items
            return all_plotted_x_values, all_plotted_y_values

        # 전체 플롯 수 계산 (파일 × 선택 컬럼)
        total_plots = 0
        for temp_col in selected_temp_cols:
            for file_data in data_list:
                if temp_col in file_data.columns:
                    total_plots += 1

        if total_plots <= 0:
            controller.current_legend_items = legend_items
            return all_plotted_x_values, all_plotted_y_values

        # 색 팔레트 선택
        if total_plots <= 10:
            colors = plt.cm.tab10(range(total_plots))
        elif total_plots <= 20:
            colors = plt.cm.tab20(range(total_plots))
        else:
            colors = plt.cm.Set3(range(total_plots))

        plot_idx = 0

        # ------------------------------------------------------------------
        # 3) 파일별 / 컬럼별로 선 그리기
        # ------------------------------------------------------------------
        for temp_col in selected_temp_cols:
            for file_idx, file_data in enumerate(data_list):
                if temp_col not in file_data.columns:
                    continue

                # 이 파일이 기준 파일인지 여부(ΔT 모드에서)
                is_reference_file = False
                if is_delta_t_mode and reference_file_name:
                    if "_file_source" in file_data.columns:
                        file_source = file_data["_file_source"].iloc[0]
                        if isinstance(file_source, str):
                            base = os.path.basename(file_source)
                            if base == reference_file_name:
                                is_reference_file = True

                # -------------------------
                # x 데이터 준비
                # -------------------------
                file_x_data_original = pd.to_numeric(file_data["x좌표"], errors="coerce")

                if center_to_zero and len(file_x_data_original) > 0:
                    file_center_value = (file_x_data_original.max() + file_x_data_original.min()) / 2
                    file_x_data = file_x_data_original - file_center_value
                else:
                    file_x_data = file_x_data_original

                # 이 파일 기준으로 줌 범위 재계산 (x_data_original과 동일한 정책)
                try:
                    start_x_str = controller.start_x.get()
                    end_x_str = controller.end_x.get()

                    if start_x_str and start_x_str.strip():
                        zoom_start_input = float(start_x_str)
                    else:
                        zoom_start_input = float(file_x_data_original.min())

                    if end_x_str and end_x_str.strip():
                        zoom_end_input = float(end_x_str)
                    else:
                        zoom_end_input = float(file_x_data_original.max())
                except (ValueError, AttributeError, TypeError):
                    zoom_start_input = float(file_x_data_original.min())
                    zoom_end_input = float(file_x_data_original.max())

                if pd.isna(zoom_start_input) or pd.isna(zoom_end_input):
                    zoom_start_input = float(file_x_data_original.min())
                    zoom_end_input = float(file_x_data_original.max())

                mask_original = (file_x_data_original >= zoom_start_input) & (file_x_data_original <= zoom_end_input)
                file_filtered_x_original = file_x_data_original[mask_original]

                # -------------------------
                # y 데이터 (온도) 준비
                # -------------------------
                temp_data = pd.to_numeric(file_data[temp_col], errors="coerce")
                file_filtered_temp = temp_data[mask_original]

                # -------------------------
                # ΔT 계산 (기준 파일과 차이)
                # -------------------------
                if is_delta_t_mode and reference_data is not None and temp_col in reference_data.columns:
                    ref_x_data = pd.to_numeric(reference_data["x좌표"], errors="coerce")
                    ref_temp_data = pd.to_numeric(reference_data[temp_col], errors="coerce")

                    valid_ref_mask = ~(ref_x_data.isna() | ref_temp_data.isna())
                    if valid_ref_mask.sum() > 1:
                        ref_x_valid = ref_x_data[valid_ref_mask].values
                        ref_temp_valid = ref_temp_data[valid_ref_mask].values

                        ref_df = pd.DataFrame({"x": ref_x_valid, "temp": ref_temp_valid})
                        ref_df = ref_df.drop_duplicates(subset=["x"]).sort_values("x")

                        if len(ref_df) > 1:
                            ref_temp_interp = np.interp(
                                file_filtered_x_original.values,
                                ref_df["x"].values,
                                ref_df["temp"].values,
                            )
                            file_filtered_temp = file_filtered_temp - ref_temp_interp

                # -------------------------
                # center_to_zero 적용된 x값으로 그리기
                # -------------------------
                if center_to_zero and len(file_x_data_original) > 0:
                    file_center_value = (file_x_data_original.max() + file_x_data_original.min()) / 2
                    plotted_x = file_filtered_x_original - file_center_value
                else:
                    plotted_x = file_filtered_x_original

                valid_mask = ~(plotted_x.isna() | file_filtered_temp.isna())
                if valid_mask.sum() <= 0:
                    continue

                plotted_x_valid = plotted_x[valid_mask]
                y_valid = file_filtered_temp[valid_mask]

                all_plotted_x_values.extend(plotted_x_valid.tolist())
                all_plotted_y_values.extend(y_valid.tolist())

                # -------------------------
                # 파일 이름 / 범례 라벨 만들기
                # -------------------------
                if "_file_source" in file_data.columns:
                    file_source = file_data["_file_source"].iloc[0]
                else:
                    file_source = f"파일 {file_idx + 1}"

                if isinstance(file_source, str):
                    full_file_name = os.path.basename(file_source)
                    file_name_without_ext = os.path.splitext(full_file_name)[0]
                    # 뒤에 _번호 등이 붙어 있으면 제거 (예: test_1 → test)
                    if "_" in file_name_without_ext:
                        file_name = file_name_without_ext.rsplit("_", 1)[0]
                    else:
                        file_name = file_name_without_ext
                else:
                    file_name = f"파일 {file_idx + 1}"

                # ΔT 모드에서 기준선 표시 꺼져 있으면 기준 파일 그래프 스킵
                if (
                    is_delta_t_mode
                    and is_reference_file
                    and hasattr(controller, "show_baseline_var")
                    and not controller.show_baseline_var.get()
                ):
                    continue

                original_label = file_name
                if hasattr(controller, "legend_labels") and original_label in controller.legend_labels:
                    label = controller.legend_labels[original_label]
                else:
                    label = original_label

                if original_label not in legend_items:
                    legend_items.append(original_label)

                # 사용자 지정 색상이 있으면 사용, 없으면 기본 색상 사용
                if hasattr(controller, "legend_colors") and original_label in controller.legend_colors:
                    current_color = controller.legend_colors[original_label]
                else:
                    current_color = colors[plot_idx % len(colors)]

                ax.plot(
                    plotted_x_valid,
                    y_valid,
                    label=label,
                    linewidth=2.0,
                    marker="o",
                    markersize=2,
                    markerfacecolor=current_color,
                    markeredgecolor=current_color,
                    markeredgewidth=0.5,
                    alpha=0.8,
                    color=current_color,
                    antialiased=True,
                )

                plot_idx += 1

        # ------------------------------------------------------------------
        # 4) ΔT 자동 y축 조정 (사용자가 y를 안 준 경우)
        # ------------------------------------------------------------------
        if is_delta_t_mode and all_plotted_y_values and not user_y_given:
            try:
                y_min = float(np.nanmin(all_plotted_y_values))
                y_max = float(np.nanmax(all_plotted_y_values))

                if not (np.isnan(y_min) or np.isnan(y_max)):
                    if y_min == y_max:
                        y_min -= 1.0
                        y_max += 1.0
                    else:
                        margin = (y_max - y_min) * 0.1
                        y_min -= margin
                        y_max += margin

                    ax.set_ylim(y_min, y_max)

                    if hasattr(controller, "start_y"):
                        controller.start_y.set(str(y_min))
                    if hasattr(controller, "end_y"):
                        controller.end_y.set(str(y_max))
            except Exception:
                pass

        # 범례 항목 목록 저장
        controller.current_legend_items = legend_items

        return all_plotted_x_values, all_plotted_y_values
