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
        raise ValueError(
            f"크기 불일치: 패턴 {pattern.size}×{pattern.size}, 필터 {flt.size}×{flt.size}"
        )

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


def judge(score_a, score_b, label_a="A", label_b="B"):
    """두 점수를 epsilon 기준으로 비교해 판정 라벨을 반환한다."""
    if abs(score_a - score_b) < EPSILON:
        return "UNDECIDED"
    return label_a if score_a > score_b else label_b


# ---------- 모드 1: 사용자 입력 (3x3) ----------
def read_matrix(title, size=3):
    """size줄을 공백 구분으로 입력받아 Matrix를 반환한다. 오류 시 처음부터 재입력."""
    while True:
        print(f"{title} ({size}줄 입력, 공백 구분)")
        rows = []
        error = False

        for _ in range(size):
            line = input().strip()
            parts = line.split()

            if len(parts) != size:
                error = True
                continue
            try:
                rows.append([float(p) for p in parts])
            except ValueError:
                error = True

        if error or len(rows) != size:
            print(f"입력 형식 오류: 각 줄에 {size}개의 숫자를 공백으로 구분해 입력하세요.\n")
            continue

        return Matrix.from_rows(rows)


def run_user_mode():
    print("\n#" + "-" * 38)
    print("# [1] 필터 입력")
    print("#" + "-" * 38)
    filter_a = read_matrix("필터 A")
    print()
    filter_b = read_matrix("필터 B")
    print("\n✓ 필터 A, B 저장 완료")

    print("\n#" + "-" * 38)
    print("# [2] 패턴 입력")
    print("#" + "-" * 38)
    pattern = read_matrix("패턴")

    score_a, time_a = measure_mac(pattern, filter_a)
    score_b, time_b = measure_mac(pattern, filter_b)
    avg_time = (time_a + time_b) / 2
    result = judge(score_a, score_b)

    print("\n#" + "-" * 38)
    print("# [3] MAC 결과")
    print("#" + "-" * 38)
    print(f"A 점수: {score_a}")
    print(f"B 점수: {score_b}")
    print(f"연산 시간(평균/10회): {avg_time:.4f} ms")
    if result == "UNDECIDED":
        print(f"판정: 판정 불가 (|A-B| < {EPSILON})")
    else:
        print(f"판정: {result}")


# ---------- 메인 ----------
def main():
    print("=== Mini NPU Simulator ===\n")
    print("[모드 선택]\n")
    print("1. 사용자 입력 (3x3)")
    print("2. data.json 분석")

    while True:
        try:
            choice = input("선택: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n프로그램을 종료합니다.")
            return

        if choice == "1":
            try:
                run_user_mode()
            except (KeyboardInterrupt, EOFError):
                print("\n입력이 중단되어 종료합니다.")
            return
        elif choice == "2":
            print("\n[data.json 분석] 준비 중입니다.")
            return
        else:
            print("⚠️ 1 또는 2를 입력하세요.")


if __name__ == "__main__":
    main()