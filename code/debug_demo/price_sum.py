"""가상 예제: 가격 목록의 합계를 구하는 짧은 프로그램(일부러 오류가 나는 버전)."""

prices = ["1200", "800", "abc", "500"]


def total(items):
    result = 0
    for item in items:
        result += int(item)
    return result


print(total(prices))
