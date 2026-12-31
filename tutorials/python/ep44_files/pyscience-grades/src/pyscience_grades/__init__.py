import sys

pass_line = 60


def average(scores):
    return sum(scores) / len(scores)


def level(score):
    if not 0 <= score <= 100:
        raise ValueError(f"分数 {score} 不对")
    return "及格" if score >= pass_line else "不及格"


def main():
    scores = [float(x) for x in sys.argv[1:]]
    m = average(scores)
    print(f"平均分 {m:.1f}，{level(m)}")
