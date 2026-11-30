import random
from bao_cao_ngay import daily_report


def generate_orders(n, seed=42):
    rng = random.Random(seed)
    k = max(1, n // 4)
    return [
        {
            "code": f"DH{i}",
            "buyer": f"khach_{rng.randint(1, k)}",
            "amount": rng.randint(50, 2000) * 1000,
        }
        for i in range(n)
    ]


if __name__ == "__main__":
    orders_3000 = generate_orders(3000)
    daily_report(orders_3000)