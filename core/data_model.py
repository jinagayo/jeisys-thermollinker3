import pandas as pd

class ExcelDataHolder:
    def __init__(self):
        self.data = None       # pandas DataFrame 타입의 데이터
        self.x_col = None      # x축에 쓸 컬럼명
        self.y_cols = []       # y축에 쓸 컬럼명들

        self.x_label = None   # 표시할 x축 라벨명  (기본은 x_col)
        self.y_labels = []    # 표시할 y축 라벨명들(legend) (기본은 y_cols)

    
    def set_data(self, df: pd.DataFrame):
        self.data = df
        
    @property  # 프로퍼티 데코레이터 : 메서드를 프로퍼티로 변환
    def x_data(self):
        if self.data is None or self.x_col is None:
            return None
        return pd.to_numeric(self.data[self.x_col], errors="coerce")

    def y_series(self, col):
        """특정 y컬럼의 숫자 데이터 반환"""
        if self.data is None or col not in self.data.columns:
            return None
        return pd.to_numeric(self.data[col], errors="coerce")