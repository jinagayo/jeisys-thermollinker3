import os
from string import ascii_uppercase as string_ascii_uppercase
import pandas as pd
from core.data_model import ExcelDataHolder


class DistributionAnalyzer:
    
    def __init__(self):
        # 단일 파일용: 하나의 holder
        self.single_holder = ExcelDataHolder()
        # 다중 파일용: 파일 하나당 holder 하나
        self.multiple_holders: list[ExcelDataHolder] = []

        # 공통 온도 컬럼 이름들 (예: ["A영역_온도", "B영역_온도", ...])
        self.temperature_columns: list[str] = []

        # 계산된 y범위
        self.y_range_single: tuple[float | None, float | None] = (None, None)
        self.y_range_multiple: tuple[float | None, float | None] = (None, None)

    # ------------------------------------------------------------------
    # 0) 외부에서 쓰기 편하라고 property 제공
    # ------------------------------------------------------------------
    @property
    def single_data(self) -> pd.DataFrame | None:
        return self.single_holder.data

    @property
    def multiple_data(self) -> list[pd.DataFrame]:
        return [h.data for h in self.multiple_holders if h.data is not None]

    # ------------------------------------------------------------------
    # 1) 외부에서 호출하는 메서드
    # ------------------------------------------------------------------
    def load_single(
        self,
        file_path: str,
        mm_value: float | None = None,
        px_value: float | None = None,
    ) -> pd.DataFrame:
        """
        단일 분포도 파일 로드 + 좌표 변환 + y범위 계산
        """
        df_data, temp_cols = self._load_single_file_core(
            file_path=file_path,
            mm_value=mm_value,
            px_value=px_value,
        )

        # holder에 데이터 세팅
        self.single_holder.set_data(df_data)
        self.single_holder.x_col = "x좌표"
        self.single_holder.y_cols = temp_cols
        self.single_holder.x_label = "x좌표"
        self.single_holder.y_labels = temp_cols[:]

        # 공통 속성 업데이트
        self.temperature_columns = temp_cols
        self.y_range_single = self.calculate_y_range(df_data, temp_cols)

        return df_data

    def load_multiple(
        self,
        file_paths: list[str],
        mm_value: float | None = None,
        px_value: float | None = None,
    ) -> list[pd.DataFrame]:
        """
        여러 분포도 파일 로드.
        - 각 파일을 ExcelDataHolder 하나에 담아서 관리
        - 모든 파일에 공통으로 존재하는 온도 컬럼만 사용
        - 전체 y범위 계산
        """
        if not file_paths:
            raise ValueError("파일 경로 리스트가 비어 있습니다.")

        self.multiple_holders = []
        all_temperature_columns_list: list[set[str]] = []

        for path in file_paths:
            try:
                df_data, temp_cols = self._load_single_file_core(
                    file_path=path,
                    mm_value=mm_value,
                    px_value=px_value,
                )
                if df_data is None or df_data.empty:
                    continue

                holder = ExcelDataHolder()
                holder.set_data(df_data)
                holder.x_col = "x좌표"
                holder.y_cols = temp_cols
                holder.x_label = "x좌표"
                holder.y_labels = temp_cols[:]

                self.multiple_holders.append(holder)
                all_temperature_columns_list.append(set(temp_cols))

            except Exception as e:
                # GUI는 DataLoader에서 처리하니까 여기서는 로그만
                print(f"[WARNING] 파일 로드 실패: {os.path.basename(path)}\n{str(e)}")
                continue

        if not self.multiple_holders:
            raise ValueError("로드된 데이터가 없습니다.")

        if not all_temperature_columns_list:
            raise ValueError("온도 컬럼을 찾을 수 없습니다.")

        # 모든 파일에 공통으로 존재하는 온도 컬럼 구하기
        common_temperature_columns = all_temperature_columns_list[0]
        for temp_cols_set in all_temperature_columns_list[1:]:
            common_temperature_columns = common_temperature_columns.intersection(temp_cols_set)

        if not common_temperature_columns:
            raise ValueError("모든 파일에 공통으로 존재하는 온도 컬럼이 없습니다.")

        self.temperature_columns = sorted(list(common_temperature_columns))

        # 각 holder의 y_cols도 공통 컬럼 기준으로 정리
        for h in self.multiple_holders:
            h.y_cols = [c for c in h.y_cols if c in self.temperature_columns]
            h.y_labels = h.y_cols[:]

        # y 범위 계산 (모든 파일 고려)
        data_list = [h.data for h in self.multiple_holders if h.data is not None]
        self.y_range_multiple = self.calculate_y_range_multiple(data_list, self.temperature_columns)

        return data_list

    # ------------------------------------------------------------------
    # 2) 단일 파일 처리 핵심
    # ------------------------------------------------------------------
    def _load_single_file_core(
        self,
        file_path: str,
        mm_value: float | None = None,
        px_value: float | None = None,
    ) -> tuple[pd.DataFrame, list[str]]:
        """
        실제 엑셀을 읽고:
        - 공백 행 제거
        - 컬럼명 자동 생성
        - 숫자 변환
        - 좌표 변환
        까지 한 번에 수행
        """
        try:
            # header=None 으로 읽고, 우리가 직접 컬럼명 붙임
            df = pd.read_excel(file_path, sheet_name="직선분석", header=None)
            df_clean = df.dropna(how="all")
        except Exception as e:
            raise Exception(f"온도 분포도 데이터 로드 실패: {e}") from e

        # 1) 컬럼명 자동 생성
        df_named, temperature_columns = self._apply_column_names(df_clean)
        df_prepared = self._prepare_numeric_and_coordinate(
            df_named,
            temperature_columns,
            mm_value=mm_value,
            px_value=px_value,
        )

        # 여기서 실제로 데이터가 있는 온도 컬럼만 다시 추려도 됨
        effective_temp_cols = [
              col for col in temperature_columns
              if col in df_prepared.columns and df_prepared[col].notna().any()
            ]

        return df_prepared, effective_temp_cols

    # ------------------------------------------------------------------
    # 3) 컬럼 이름 관련
    # ------------------------------------------------------------------
    def _apply_column_names(self, df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
        if df is None or df.empty:
            return df, []

        col_count = len(df.columns)
        col_names = ["x좌표"]
        alphabet = list(string_ascii_uppercase)

        # 두 번째 컬럼부터 A영역_온도, B영역_온도, ...
        for i in range(1, col_count):
            col_names.append(f"{alphabet[i - 1]}영역_온도")

        new_names = col_names[:col_count]
        df_named = df.copy()
        df_named.columns = new_names

        temperature_columns = [col for col in new_names if col != "x좌표"]
        return df_named, temperature_columns

    # ------------------------------------------------------------------
    # 4) 숫자 변환 + 좌표 변환
    # ------------------------------------------------------------------
    def _prepare_numeric_and_coordinate(
        self,
        df: pd.DataFrame,
        temperature_columns: list[str],
        mm_value: float | None = None,
        px_value: float | None = None,
    ) -> pd.DataFrame:
        if df is None or df.empty:
            return df

        df_data = df.copy()

        # x좌표 숫자 변환
        if "x좌표" in df_data.columns:
            df_data["x좌표"] = pd.to_numeric(df_data["x좌표"], errors="coerce")

        # 온도 컬럼 숫자 변환
        for temp_col in temperature_columns:
            if temp_col in df_data.columns:
                df_data[temp_col] = pd.to_numeric(df_data[temp_col], errors="coerce")

        # x좌표 기준으로만 NaN 제거 (필수값)
        df_data = df_data[df_data["x좌표"].notna()].copy()
        df_data = df_data.reset_index(drop=True)

        # 실제 데이터가 있는 온도 컬럼만 남기기
        valid_temp_cols : list[str] = []
        for temp_col in temperature_columns:
         if temp_col in df_data.columns:
            if df_data[temp_col].notna().any():   #하나라도 값이 있으면 살림
                valid_temp_cols.append(temp_col)


        # 좌표 자동 변환 (px → mm)
        df_data = self.apply_coordinate_conversion(
            df_data,
            mm_value=mm_value,
            px_value=px_value,
        )

        return df_data

    def apply_coordinate_conversion(
        self,
        data: pd.DataFrame,
        mm_value: float | None = None,
        px_value: float | None = None,
    ) -> pd.DataFrame:
        """
        좌표 자동 변환.
        - mm_value: 실제 mm 거리 (예: 10mm)
        - px_value: 픽셀 거리 (예: 38px)
        - ratio = mm_value / px_value
        - x좌표(px) * ratio → x좌표(mm)
        """
        try:
            if data is None or data.empty:
                return data
            if mm_value is None or px_value is None:
                return data
            if px_value <= 0:
                return data

            conversion_ratio = mm_value / px_value
            if conversion_ratio == 1.0:
                return data

            data = data.copy()
            if "x좌표" in data.columns:
                data["x좌표"] = data["x좌표"] * conversion_ratio

            return data
        except Exception as e:
            print(f"자동 좌표 변환 적용 중 오류(무시됨): {e}")
            return data

    # ------------------------------------------------------------------
    # 5) y 범위 계산 (단일 / 다중)
    # ------------------------------------------------------------------
    def calculate_y_range(
        self,
        data: pd.DataFrame | None = None,
        temperature_columns: list[str] | None = None,
    ) -> tuple[float | None, float | None]:
        if data is None:
            data = self.single_holder.data
        if data is None or data.empty:
            return (None, None)

        if temperature_columns is None:
            temperature_columns = self.temperature_columns
        if not temperature_columns:
            return (None, None)

        y_min = float("inf")
        y_max = -float("inf")

        for temp_col in temperature_columns:
            if temp_col not in data.columns:
                continue

            y_data = pd.to_numeric(data[temp_col], errors="coerce")
            valid_y = y_data.dropna()
            if not valid_y.empty:
                y_min = min(y_min, float(valid_y.min()))
                y_max = max(y_max, float(valid_y.max()))

        if y_min == float("inf") or y_max == float("-inf"):
            return (None, None)

        y_range = y_max - y_min
        if y_range > 0:
            y_min = y_min - y_range * 0.05
            y_max = y_max + y_range * 0.15
        else:
            if y_min != 0:
                y_min = y_min - abs(y_min) * 0.1
                y_max = y_max + abs(y_max) * 0.1
            else:
                y_min = -1.0
                y_max = 1.0

        return (y_min, y_max)

    def calculate_y_range_multiple(
        self,
        data_list: list[pd.DataFrame] | None = None,
        temperature_columns: list[str] | None = None,
    ) -> tuple[float | None, float | None]:
        if data_list is None:
            data_list = [h.data for h in self.multiple_holders if h.data is not None]
        if not data_list:
            return (None, None)

        if temperature_columns is None:
            temperature_columns = self.temperature_columns
        if not temperature_columns:
            return (None, None)

        y_min = float("inf")
        y_max = -float("inf")

        for data in data_list:
            if data is None or data.empty:
                continue

            for temp_col in temperature_columns:
                if temp_col not in data.columns:
                    continue

                y_data = pd.to_numeric(data[temp_col], errors="coerce")
                valid_y = y_data.dropna()
                if not valid_y.empty:
                    y_min = min(y_min, float(valid_y.min()))
                    y_max = max(y_max, float(valid_y.max()))

        if y_min == float("inf") or y_max == float("-inf"):
            return (None, None)

        y_range = y_max - y_min
        if y_range > 0:
            y_min = y_min - y_range * 0.05
            y_max = y_max + y_range * 0.15
        else:
            if y_min != 0:
                y_min = y_min - abs(y_min) * 0.1
                y_max = y_max + abs(y_max) * 0.1
            else:
                y_min = -1.0
                y_max = 1.0

        return (y_min, y_max)

    # ------------------------------------------------------------------
    # 6) 유틸: 특정 컬럼 숫자로 변환
    # ------------------------------------------------------------------
    def prepare_all_data(self, time_col: str, data: pd.DataFrame | None = None):
        """
        시간/좌표 컬럼을 숫자로 변환해서 반환
        (기본은 단일 파일 holder 기준)
        """
        if data is None:
            data = self.single_holder.data

        if data is None or data.empty:
            return None
        if time_col not in data.columns:
            return None

        return pd.to_numeric(data[time_col], errors="coerce")