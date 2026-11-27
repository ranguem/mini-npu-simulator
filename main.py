import time

EPSILON = 1e-9   # 동점 판정용 허용오차


class Matrix:
    """n×n 정사각 2차원 배열 (패턴/필터 공용)"""

    def __init__(self, size, rows=None):
        self.size = size
        if rows is None:
            self.data = [[0.0] * size for _ in range(size)]
        else:
            self.data = [[float(v) for v in row] for row in rows]

    def get(self, r, c):
        """(r, c) 위치의 값을 읽는다."""
        return self.data[r][c]

    def set(self, r, c, value):
        """(r, c) 위치에 값을 저장한다."""
        self.data[r][c] = float(value)

    @classmethod
    def from_rows(cls, rows):
        """2차원 리스트로 Matrix를 만든다. n×n이 아니면 ValueError."""
        size = len(rows)
        if size == 0:
            raise ValueError("빈 배열입니다.")
        for row in rows:
            if len(row) != size:
                raise ValueError(f"{size}×{size} 형태가 아닙니다.")
        return cls(size, rows)


def mac(pattern, flt):
    """같은 위치끼리 곱하고 모두 더한다 (MAC). 크기가 다르면 ValueError."""
    if pattern.size != flt.size:
        raise ValueError(f"크기 불일치: 패턴 {pattern.size}×{pattern.size}, 필터 {flt.size}×{flt.size}")

    total = 0.0
    for r in range(pattern.size):
        for c in range(pattern.size):
            total += pattern.get(r, c) * flt.get(r, c)
    return total


def measure_mac(pattern, flt, repeat=10):
    """MAC을 repeat회 측정해 (점수, 평균 시간 ms)를 반환한다."""
    times = []
    score = 0.0
    for _ in range(repeat):
        start = time.perf_counter()
        score = mac(pattern, flt)
        end = time.perf_counter()
        times.append((end - start) * 1000)
    return score, sum(times) / len(times)


def main():
    # 3단계 임시 테스트 (이후 단계에서 교체합니다)
    cross = Matrix.from_rows([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    x_mark = Matrix.from_rows([[1, 0, 1], [0, 1, 0], [1, 0, 1]])
    pattern = Matrix.from_rows([[1, 0, 1], [0, 1, 0], [1, 0, 1]])

    score_a, time_a = measure_mac(pattern, cross)
    score_b, time_b = measure_mac(pattern, x_mark)
    print(f"A(십자가 필터) 점수: {score_a}  ({time_a:.4f} ms)")
    print(f"B(X 필터) 점수: {score_b}  ({time_b:.4f} ms)")


if __name__ == "__main__":
    main()