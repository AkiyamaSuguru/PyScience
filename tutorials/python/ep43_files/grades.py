pass_line = 60


def average(scores):
    return sum(scores) / len(scores)


def level(score):
    if not 0 <= score <= 100:
        raise ValueError(f"分数 {score} 不对")
    return "及格" if score >= pass_line else "不及格"
