import json
import os
import time

EPSILON = 1e-9   # 동점 판정용 허용오차
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


class Matrix:
    """n×n 정사각 2차원 배열 (패턴/필터 공용)"""

    def __init__(self, size, rows=None):
        self.size = size
        if rows is None:
            self.data = [[0.0] * size for _ in range(size)]
        else:
            self.data = [[float(v) for v in row] for row in rows]

    def get(self, r, c):
        return self.data[r][c]

    def set(self, r, c, value):
        self.data[r][c] = float(value)

    @classmethod
    def from_rows(cls, rows):
        """2차원 리스트로 Matrix를 만든다. n×n이 아니면 ValueError."""
        if not isinstance(rows, list) or len(rows) == 0:
            raise ValueError("빈 배열이거나 배열이 아닙니다.")
        size = len(rows)
        for row in rows:
            if not isinstance(row, list) or len(row) != size:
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


# ---------- 라벨 정규화 ----------
def normalize_label(raw):
    """'+', 'x', 'cross' 등을 표준 라벨 'Cross' / 'X'로 바꾼다. 알 수 없으면 None."""
    if not isinstance(raw, str):
        return None
    text = raw.strip().lower()
    if text in ("+", "cross"):
        return "Cross"
    if text == "x":
        return "X"
    return None


# ---------- 모드 1: 사용자 입력 (3x3) ----------
def read_matrix(title, size=3):
    """size줄을 공백 구분으로 입력받아 Matrix를 반환한다. 오류 시 처음부터 재입력."""
    while True:
        print(f"{title} ({size}줄 입력, 공백 구분)")
        rows = []
        error = False

        for _ in range(size):
            parts = input().strip().split()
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


def print_header(text):
    print("\n#" + "-" * 38)
    print(f"# {text}")
    print("#" + "-" * 38)


def run_user_mode():
    print_header("[1] 필터 입력")
    filter_a = read_matrix("필터 A")
    print()
    filter_b = read_matrix("필터 B")
    print("\n✓ 필터 A, B 저장 완료")

    print_header("[2] 패턴 입력")
    pattern = read_matrix("패턴")

    score_a, time_a = measure_mac(pattern, filter_a)
    score_b, time_b = measure_mac(pattern, filter_b)
    avg_time = (time_a + time_b) / 2
    result = judge(score_a, score_b)

    print_header("[3] MAC 결과")
    print(f"A 점수: {score_a}")
    print(f"B 점수: {score_b}")
    print(f"연산 시간(평균/10회): {avg_time:.4f} ms")
    if result == "UNDECIDED":
        print(f"판정: 판정 불가 (|A-B| < {EPSILON})")
    else:
        print(f"판정: {result}")

    print_header("[4] 성능 분석 (3×3, 평균/10회)")
    print(f"{'크기':<8}{'평균 시간(ms)':>15}{'연산 횟수':>10}")
    print("-" * 33)
    print(f"{'3×3':<8}{avg_time:>15.4f}{9:>10}")


# ---------- 모드 2: data.json 분석 ----------
def load_json():
    """data.json을 읽는다. 실패하면 (None, 사유)를 반환한다."""
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f), None
    except FileNotFoundError:
        return None, "data.json 파일을 찾을 수 없습니다."
    except json.JSONDecodeError as e:
        return None, f"data.json 형식이 올바르지 않습니다. ({e})"
    except OSError as e:
        return None, f"파일을 읽을 수 없습니다. ({e})"


def load_filters(data):
    """filters를 읽어 {크기: {'Cross': Matrix, 'X': Matrix}} 로 반환한다."""
    filters = {}
    raw_filters = data.get("filters")
    if not isinstance(raw_filters, dict):
        print("⚠️ filters 항목이 없거나 형식이 올바르지 않습니다.")
        return filters

    for key, group in raw_filters.items():
        try:
            if not key.startswith("size_"):
                raise ValueError("키가 size_N 형식이 아닙니다.")
            size = int(key.split("_")[1])
            if not isinstance(group, dict):
                raise ValueError("필터 묶음이 dict가 아닙니다.")

            loaded = {}
            for raw_label, rows in group.items():
                label = normalize_label(raw_label)
                if label is None:
                    raise ValueError(f"알 수 없는 필터 라벨: {raw_label!r}")
                matrix = Matrix.from_rows(rows)
                if matrix.size != size:
                    raise ValueError(f"필터 크기 불일치: 키 {size}, 실제 {matrix.size}")
                loaded[label] = matrix

            if "Cross" not in loaded or "X" not in loaded:
                raise ValueError("Cross 또는 X 필터가 없습니다.")

            filters[size] = loaded
            print(f"✓ {key:<8} 필터 로드 완료 (Cross, X)")
        except (ValueError, IndexError, TypeError) as e:
            print(f"✗ {key:<8} 필터 로드 실패: {e}")
    return filters


def parse_size_from_key(key):
    """'size_13_2' -> 13. 형식이 틀리면 ValueError."""
    parts = key.split("_")
    if len(parts) != 3 or parts[0] != "size":
        raise ValueError("키가 size_N_idx 형식이 아닙니다.")
    return int(parts[1])


def analyze_pattern(key, item, filters):
    """패턴 하나를 판정한다. (판정 결과 dict, 실패 사유 또는 None) 반환."""
    try:
        size = parse_size_from_key(key)
        if not isinstance(item, dict) or "input" not in item or "expected" not in item:
            raise ValueError("input 또는 expected 항목이 없습니다.")

        expected = normalize_label(item["expected"])
        if expected is None:
            raise ValueError(f"알 수 없는 expected 값: {item['expected']!r}")

        pattern = Matrix.from_rows(item["input"])
        if size not in filters:
            raise ValueError(f"size_{size} 필터가 없습니다.")
        if pattern.size != size:
            raise ValueError(f"크기 불일치: 키 {size}×{size}, 패턴 {pattern.size}×{pattern.size}")

        cross_score = mac(pattern, filters[size]["Cross"])
        x_score = mac(pattern, filters[size]["X"])
        decision = judge(cross_score, x_score, "Cross", "X")

        return {
            "cross": cross_score,
            "x": x_score,
            "decision": decision,
            "expected": expected,
        }, None
    except (ValueError, TypeError) as e:
        return None, str(e)


def run_performance(filters):
    """크기별 MAC 평균 시간을 측정해 표로 출력한다."""
    print_header("[3] 성능 분석 (평균/10회)")
    print(f"{'크기':<10}{'평균 시간(ms)':>15}{'연산 횟수':>10}")
    print("-" * 35)

    # 3×3 은 고정 패턴/필터로 측정
    sizes = [3] + sorted(filters.keys())
    for size in sizes:
        if size == 3:
            pattern = Matrix(3, [[1, 0, 1], [0, 1, 0], [1, 0, 1]])
            flt = Matrix(3, [[0, 1, 0], [1, 1, 1], [0, 1, 0]])
        else:
            flt = filters[size]["Cross"]
            pattern = flt
        _, avg_time = measure_mac(pattern, flt)
        label = f"{size}×{size}"
        print(f"{label:<10}{avg_time:>15.4f}{size * size:>10}")


def run_json_mode():
    data, error = load_json()
    if error:
        print(f"\n⚠️ {error}")
        return

    print_header("[1] 필터 로드")
    filters = load_filters(data)

    print_header("[2] 패턴 분석 (라벨 정규화 적용)")
    patterns = data.get("patterns")
    if not isinstance(patterns, dict) or not patterns:
        print("⚠️ patterns 항목이 없거나 형식이 올바르지 않습니다.")
        patterns = {}

    total = 0
    passed = 0
    failures = []

    for key, item in patterns.items():
        total += 1
        print(f"--- {key} ---")
        result, reason = analyze_pattern(key, item, filters)

        if result is None:
            print(f"판정: 오류 | FAIL ({reason})")
            failures.append((key, reason))
            continue

        print(f"Cross 점수: {result['cross']}")
        print(f"X 점수: {result['x']}")
        ok = result["decision"] == result["expected"]
        if ok:
            passed += 1
            print(f"판정: {result['decision']} | expected: {result['expected']} | PASS")
        else:
            if result["decision"] == "UNDECIDED":
                reason = "동점(UNDECIDED) 처리 규칙에 따라 FAIL"
            else:
                reason = f"판정 {result['decision']} ≠ expected {result['expected']}"
            print(f"판정: {result['decision']} | expected: {result['expected']} | FAIL ({reason})")
            failures.append((key, reason))

    run_performance(filters)

    print_header("[4] 결과 요약")
    print(f"총 테스트: {total}개")
    print(f"통과: {passed}개")
    print(f"실패: {total - passed}개")
    if failures:
        print("\n실패 케이스:")
        for key, reason in failures:
            print(f"- {key}: {reason}")
    print('\n(상세 원인 분석 및 복잡도 설명은 README.md의 "결과 리포트" 섹션 참고)')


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
            run_json_mode()
            return
        else:
            print("⚠️ 1 또는 2를 입력하세요.")


if __name__ == "__main__":
    main()