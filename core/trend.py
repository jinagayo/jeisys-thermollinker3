import pandas as pd
from core.data_model import ExcelDataHolder

class TrendAnalyzer:

    def __init__(self):
        self.data_holder = ExcelDataHolder()
        self.zoom_range = (None, None)       #(start, end)
        self.y_range = (None, None)          #(min, max)
    
    def load_trend_data(self, excel_path: str):
        # 1. 엑셀 읽기 
        df = pd.read_excel(excel_path, sheet_name="직선그래프데이터", header=1)
        df_clean = df.dropna(how="all")

        # 2. 데이터 보관
        self.data_holder.set_data(df_clean)

        # 3. x/y 컬럼 선택 
        self._detect_columns()

        # 4. zoom / y 범위 자동 계산
        self.zoom_range = self.calculate_zoom_range()
        self.y_range = self.calculate_y_range()



    def _detect_columns(self):
        data = self.data_holder.data
        if data is None or data.empty:
            return 

        y_cols = [
                col
                for col in data.columns
                if any(
                    keyword in str(col).lower()
                    for keyword in ("직선", "max", "온도", "temp")
                )
            ]
        x_col = next(
               ( col 
                for col in data.columns
                if any(
                    keyword in str(col).lower()
                    for keyword in ("시간", "time", "sec", "second", "초")
                )
            ),
            (data.columns[0] if len(data.columns) > 0 else None),
            )
        
        # holder에 저장
        self.data_holder.x_col = x_col
        self.data_holder.y_cols = y_cols
        self.data_holder.x_label = x_col
        self.data_holder.y_labels = y_cols[:]  # 리스트 복사


    def calculate_zoom_range(self):
        data = self.data_holder.data
        x_data = self.data_holder.x_data

        if data is None or x_data is None:
            return (None, None)

        if self.data_holder.y_cols:
            peak_time = self.find_peak_time()
            if peak_time is not None and not pd.isna(peak_time):
                zoom_start = max(peak_time - 10.0, float(x_data.min()))
                zoom_end = min(peak_time + 0.5, float(x_data.max()))
            else:
                zoom_start = float(x_data.min())
                zoom_end = float(x_data.max())
        else:
            zoom_start = float(x_data.min())
            zoom_end = float(x_data.max())

        return (zoom_start, zoom_end)

    
    def find_peak_time(self):
        data = self.data_holder.data
        x_data = self.data_holder.x_data

        if data is None or x_data is None or not self.data_holder.y_cols:
            return None

        max_temp_overall = -float("inf")
        peak_time = None

        for y_col in self.data_holder.y_cols:
            if y_col not in data.columns:
                continue

            y_series = self.data_holder.y_series(y_col)
            if y_series is None:
                continue

            valid_mask = ~(x_data.isna() | y_series.isna())
            valid_x = x_data[valid_mask]
            valid_y = y_series[valid_mask]

            if valid_y.empty:
                continue

            col_max = valid_y.max()
            if col_max > max_temp_overall:
                max_temp_overall = col_max
                max_idx = valid_y.idxmax()
                try:
                    peak_time = valid_x.loc[max_idx]
                except KeyError:
                    peak_pos = valid_y.values.argmax()   # argmax() : 최대값의 위치를 반환하는 메서드
                    if 0 <= peak_pos < len(valid_x.values):
                        peak_time = valid_x.values[peak_pos]
                
        return peak_time



    def calculate_y_range(self):
        data = self.data_holder.data
        if data is None or data.empty:
            return None, None

        # 온도 컬럼이 없으면 범위 설정 불가
        if not self.data_holder.y_cols:
            return None, None

        # 모든 온도 컬럼의 최소값과 최대값 찾기 
        y_min = float("inf")
        y_max = -float("inf")

        for y_col in self.data_holder.y_cols:
            if y_col not in data.columns:
                continue

            y_series = self.data_holder.y_series(y_col)
            if y_series is None:
                continue
            valid_y = y_series.dropna()   # dropna() : NaN 값을 제거하는 메서드
            if valid_y.empty:
                continue

            y_min = min(y_min, float(valid_y.min()))
            y_max = max(y_max, float(valid_y.max()))
        
        if y_min == float("inf") or y_max == float("-inf"):
            return None, None

        y_range = y_max - y_min
        y_min = y_min - y_range * 0.05
        y_max = y_max + y_range * 0.05

        return y_min, y_max
