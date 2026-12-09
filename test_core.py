"""Chạy: python test_core.py"""
import pandas as pd

from core import rank, suggest_fix, trip_len, trip_total, verdict

df = pd.DataFrame([
    {"city": "A", "region": "X", "transport_hn": 1_000_000, "transport_hcm": 2_000_000,
     "lodging_per_night": 500_000, "food_per_day": 200_000, "activity_per_day": 100_000},
    {"city": "B", "region": "X", "transport_hn": 200_000, "transport_hcm": 200_000,
     "lodging_per_night": 100_000, "food_per_day": 100_000, "activity_per_day": 0},
])
a = df.iloc[0]

# 3 người, 3 ngày: 3tr đi lại + 500k×2 đêm×2 phòng + 200k×3×3 + 100k×3×3 = 3tr + 2tr + 1.8tr + 0.9tr
assert trip_total(a, "Hà Nội", 3, 3, "Vừa phải") == 7_700_000
assert trip_total(a, "Hà Nội", 3, 3, "Tiết kiệm") == 7_700_000 * 0.8
assert trip_total(a, "Hà Nội", 1, 1, "Vừa phải") == 1_300_000  # 1 ngày = 0 đêm

assert verdict(-1, 100) == "red" and verdict(15, 100) == "yellow" and verdict(16, 100) == "green"
assert list(rank(df, 1e7, "Hà Nội", 3, 3, "Vừa phải")["city"]) == ["B", "A"]

# Vừa phải 7.7tr, Tiết kiệm 6.16tr -> ngân sách 6.5tr thì gợi ý giảm phong cách
assert suggest_fix(df, "A", 6_500_000, "Hà Nội", 3, 3, "Vừa phải")[1] == {"style": "Tiết kiệm"}
# đã Tiết kiệm, bớt 1 ngày: (3tr+1tr+1.2tr+0.6tr)×0.8 = 4.64tr
assert suggest_fix(df, "A", 5_000_000, "Hà Nội", 3, 3, "Tiết kiệm")[1] == {"days": 2}
assert suggest_fix(df, "A", 2_000_000, "Hà Nội", 3, 3, "Tiết kiệm")[1] == {"city": "B"}
assert suggest_fix(df, "A", 10, "Hà Nội", 3, 3, "Tiết kiệm") is None
assert trip_len(3) == "3N2Đ" and trip_len(1) == "Đi về trong ngày"
print("OK")
