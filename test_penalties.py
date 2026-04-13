#!/usr/bin/env python3
"""
test_penalties.py
-----------------
Kiểm tra toàn bộ các tiêu chí trừ điểm trong Stage_1 đến Stage_4:

  (-100) Infinite loops / code không dừng
  (-100) Any code that does not terminate
  (-10)  Use of the input() function
  (-10)  Use of sorting (sorted / .sort)
  (-10)  Use of additional libraries

Chạy: python3 test_penalties.py
"""

import ast
import os
import sys
import threading
import unittest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

STAGE_FILES = [
    "Stage_1_Basics.py",
    "Stage_2_IngredientData.py",
    "Stage_3_Inventory.py",
    "Stage_4_Kitchen.py",
]

# Các module được phép import sẵn trong template gốc của đề
ALLOWED_MODULES = {
    "Stage_1_Basics.py":        set(),
    "Stage_2_IngredientData.py": {"Stage_1_Basics"},
    "Stage_3_Inventory.py":     {"Stage_1_Basics", "Stage_2_IngredientData"},
    "Stage_4_Kitchen.py":       {"Stage_1_Basics", "Stage_2_IngredientData",
                                  "Stage_3_Inventory"},
}

TIMEOUT_SEC = 3  # thời gian tối đa (giây) mỗi lần gọi hàm


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _read_ast(filename):
    path = os.path.join(BASE_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        source = f.read()
    return ast.parse(source, filename=filename)


def _run_with_timeout(func, args=()):
    """
    Chạy func(*args) trong thread riêng.
    Trả về (completed, result, exception).
    completed=False  →  timeout (hàm không dừng).
    """
    completed = [False]
    result    = [None]
    exc       = [None]

    def _target():
        try:
            result[0]    = func(*args)
            completed[0] = True
        except Exception as e:
            exc[0]       = e
            completed[0] = True

    t = threading.Thread(target=_target, daemon=True)
    t.start()
    t.join(TIMEOUT_SEC)
    return completed[0], result[0], exc[0]


# ---------------------------------------------------------------------------
# 1. Kiểm tra KHÔNG dùng input()   (-10 mỗi lần)
# ---------------------------------------------------------------------------

class TestNoInputFunction(unittest.TestCase):
    """(-10) Phát hiện lời gọi input() trong bất kỳ file nào."""

    def _violations(self, filename):
        tree = _read_ast(filename)
        found = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                f = node.func
                if isinstance(f, ast.Name) and f.id == "input":
                    found.append(f"Line {node.lineno}: input() được gọi")
        return found

    def test_stage1_no_input(self):
        v = self._violations("Stage_1_Basics.py")
        self.assertEqual([], v, f"Stage_1_Basics.py  →  {v}")

    def test_stage2_no_input(self):
        v = self._violations("Stage_2_IngredientData.py")
        self.assertEqual([], v, f"Stage_2_IngredientData.py  →  {v}")

    def test_stage3_no_input(self):
        v = self._violations("Stage_3_Inventory.py")
        self.assertEqual([], v, f"Stage_3_Inventory.py  →  {v}")

    def test_stage4_no_input(self):
        v = self._violations("Stage_4_Kitchen.py")
        self.assertEqual([], v, f"Stage_4_Kitchen.py  →  {v}")


# ---------------------------------------------------------------------------
# 2. Kiểm tra KHÔNG dùng sorted() / .sort()   (-10 mỗi lần)
# ---------------------------------------------------------------------------

class TestNoSorting(unittest.TestCase):
    """(-10) Phát hiện sorted() hoặc .sort() trong bất kỳ file nào."""

    def _violations(self, filename):
        tree = _read_ast(filename)
        found = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                f = node.func
                if isinstance(f, ast.Name) and f.id == "sorted":
                    found.append(f"Line {node.lineno}: sorted() được gọi")
                if isinstance(f, ast.Attribute) and f.attr == "sort":
                    found.append(f"Line {node.lineno}: .sort() được gọi")
        return found

    def test_stage1_no_sorting(self):
        v = self._violations("Stage_1_Basics.py")
        self.assertEqual([], v, f"Stage_1_Basics.py  →  {v}")

    def test_stage2_no_sorting(self):
        v = self._violations("Stage_2_IngredientData.py")
        self.assertEqual([], v, f"Stage_2_IngredientData.py  →  {v}")

    def test_stage3_no_sorting(self):
        v = self._violations("Stage_3_Inventory.py")
        self.assertEqual([], v, f"Stage_3_Inventory.py  →  {v}")

    def test_stage4_no_sorting(self):
        v = self._violations("Stage_4_Kitchen.py")
        self.assertEqual([], v, f"Stage_4_Kitchen.py  →  {v}")


# ---------------------------------------------------------------------------
# 3. Kiểm tra KHÔNG import thêm thư viện   (-10 mỗi lần)
# ---------------------------------------------------------------------------

class TestNoExtraImports(unittest.TestCase):
    """(-10) Phát hiện import thêm thư viện ngoài template gốc."""

    def _violations(self, filename):
        tree = _read_ast(filename)
        allowed = ALLOWED_MODULES[filename]
        found = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    if root not in allowed:
                        found.append(
                            f"Line {node.lineno}: 'import {alias.name}' không được phép"
                        )
            elif isinstance(node, ast.ImportFrom):
                root = (node.module or "").split(".")[0]
                if root not in allowed:
                    found.append(
                        f"Line {node.lineno}: 'from {node.module} import ...' không được phép"
                    )
        return found

    def test_stage1_no_extra_imports(self):
        v = self._violations("Stage_1_Basics.py")
        self.assertEqual([], v, f"Stage_1_Basics.py  →  {v}")

    def test_stage2_no_extra_imports(self):
        v = self._violations("Stage_2_IngredientData.py")
        self.assertEqual([], v, f"Stage_2_IngredientData.py  →  {v}")

    def test_stage3_no_extra_imports(self):
        v = self._violations("Stage_3_Inventory.py")
        self.assertEqual([], v, f"Stage_3_Inventory.py  →  {v}")

    def test_stage4_no_extra_imports(self):
        v = self._violations("Stage_4_Kitchen.py")
        self.assertEqual([], v, f"Stage_4_Kitchen.py  →  {v}")


# ---------------------------------------------------------------------------
# 4. Kiểm tra KHÔNG có Infinite loop / code không dừng   (-100 mỗi lần)
#    Mỗi hàm được gọi với nhiều input khác nhau trong thread có timeout.
# ---------------------------------------------------------------------------

import Stage_1_Basics as S1
from Stage_2_IngredientData import IngredientData
from Stage_3_Inventory import Inventory
from Stage_4_Kitchen import Kitchen


class TestTermination(unittest.TestCase):
    """(-100) Mỗi hàm phải kết thúc trong vòng 3 giây."""

    def _ok(self, func, args=()):
        completed, _, exc = _run_with_timeout(func, args)
        label = f"{func.__qualname__}{args!r}"
        self.assertTrue(
            completed,
            f"TIMEOUT {TIMEOUT_SEC}s: {label} — có thể là infinite loop!"
        )

    # ── Stage 1 ──────────────────────────────────────────────────────────────

    def test_s1_analysis(self):
        for v in [0, 0.0, 1, -0.5, True, False, "hello", "hi", "", None, [], 42]:
            self._ok(S1.analysis, (v,))

    def test_s1_number_time(self):
        for a, b in [(2,4),(1,3),(0,0),(True,False),(1.0,2),
                     ("a","b"),(None,1),(1,[2]),(-1,-3),(100,99)]:
            self._ok(S1.number_time, (a, b))

    def test_s1_is_more_than_double(self):
        for a, b in [(5,2),(2,1),(0,-1),("a",1),(True,1.0),(1,[2]),
                     (-3,-2),(100,50),(100,49.999)]:
            self._ok(S1.is_more_than_double, (a, b))

    def test_s1_redact(self):
        for s in ["", "Hello World 123!", "ABC123!@#",
                  "a" * 100_000,          # chuỗi rất dài
                  None, 42, []]:
            self._ok(S1.redact, (s,))

    def test_s1_is_better_wine_than(self):
        w1 = {"vintage": 2020, "country": "France",    "price": 600.0}
        w2 = {"vintage": 2000, "country": "Australia", "price": 100.0}
        w3 = {"vintage": 1800, "country": "fran",      "price": 50.0}
        for a, b in [(w1,w2),(w2,w1),(w1,w1),(w2,w2),(w3,w1),(w1,w3)]:
            self._ok(S1.is_better_wine_than, (a, b))

    def test_s1_best_wine(self):
        w1 = {"vintage": 2020, "country": "France",    "price": 600.0}
        w2 = {"vintage": 2000, "country": "Australia", "price": 100.0}
        for lst in [[], [w1], [w2], [w1,w2], [w2,w1], [w1]*500, [w2]*500]:
            self._ok(S1.best_wine, (lst,))

    def test_s1_country_game(self):
        for lst in [[], ["A"], ["AB","BC","CD"],
                    [""]*200,
                    ["X"*50]*200,            # nhiều phần tử dài
                    ["XY","YZ","ZA"]*1000]:  # list rất dài
            self._ok(S1.country_game, (lst,))

    def test_s1_board_plane(self):
        cases = [
            ("", ""),
            ("A"*200, "B"*200),   # cân bằng lớn
            ("A"*2000, "B"*1),    # FC >> EC
            ("A"*1,    "B"*2000), # EC >> FC
            ("A"*21,   "B"*7),    # tỉ lệ 3:1 chính xác
            (None, "abc"),
            ("abc", None),
            (123, "abc"),
            ("abc", 456),
        ]
        for fc, ec in cases:
            self._ok(S1.board_plane, (fc, ec))

    # ── Stage 2 ──────────────────────────────────────────────────────────────

    def test_s2_init(self):
        cases = [(1,"apple",5),(0,"",0),("bad","name","qty"),
                 (1.0,"ok",3.0),(True,"a",False),(-999,"x",-999)]
        for a, b, c in cases:
            self._ok(IngredientData, (a, b, c))

    def test_s2_str(self):
        for ing in [IngredientData(1,"apple",5), IngredientData(0,"",0),
                    IngredientData(-1,"x",999)]:
            self._ok(str, (ing,))

    # ── Stage 3 ──────────────────────────────────────────────────────────────

    def test_s3_init(self):
        cases = [[], ["apple"], ["a","b","c"],
                 ["x"]*2000,              # nhiều phần tử giống nhau
                 ["a","b","a","c"]*500]   # nhiều duplicate
        for lst in cases:
            self._ok(Inventory, (lst,))

    def test_s3_get_by_id(self):
        inv = Inventory(["apple","banana","cherry"])
        for v in [0, 1, 2, -1, 99, "apple", True, False, None, 0.0, []]:
            self._ok(inv.get_ingredient_by_id, (v,))

    def test_s3_get_by_name(self):
        inv = Inventory(["apple","banana","cherry"])
        for v in ["apple","banana","notexist","",0,True,None,0.0,[]]:
            self._ok(inv.get_ingredient_by_name, (v,))

    def test_s3_add_amount(self):
        inv = Inventory(["apple","banana"])
        for a, b in [(0,5),(1,-3),(0,0),("x",1),(0,1.0),(True,1),(1,True),
                     (0, 10**9)]:     # số rất lớn
            self._ok(inv.add_amount_of_ingredient, (a, b))

    def test_s3_new_ingredient(self):
        inv = Inventory(["apple"])
        for v in ["banana","apple","cherry",None,0,True,False,0.0,"",[],
                  "x"*10000]:         # tên rất dài
            self._ok(inv.new_ingredient, (v,))

    # ── Stage 4 ──────────────────────────────────────────────────────────────

    def test_s4_init(self):
        self._ok(Kitchen, (["apple","banana"], [[0,1],[1]]))
        self._ok(Kitchen, ([], []))
        self._ok(Kitchen, (["a"]*200, [[0]*50]*50))

    def test_s4_is_recipe_ready(self):
        k = Kitchen(["apple","custard","egg"],
                    [[0,0,0,0,0,1,1,1,2],[2,1,1,0,0,2,1],[],[3]])
        for v in [0,1,2,3,-1,4,"x",True,False,0.0,None]:
            self._ok(k.is_recipe_ready, (v,))

    def test_s4_buy_ingredient(self):
        k = Kitchen(["apple","custard","egg"], [[0,1,2]])
        for a, b in [(0,5),(0,0),(0,-1),(0,1.0),("x",1),(True,1),(0,True),
                     (99,1),(0, 10**9)]:
            self._ok(k.buy_ingredient, (a, b))

    def test_s4_cook(self):
        k = Kitchen(["apple","custard","egg"],
                    [[0,0,0,0,0,1,1,1,2],[2,1,1,0,0,2,1],[],[3]])
        k.buy_ingredient(0, 100)
        k.buy_ingredient(1, 100)
        k.buy_ingredient(2, 100)
        for v in [0,1,2,3,-1,4,"x",True,False,0.0,None]:
            self._ok(k.cook, (v,))

    def test_s4_get_ingredient_table(self):
        k = Kitchen(["apple","custard","egg"],
                    [[0,0,0,0,0,1,1,1,2],[2,1,1,0,0,2,1],[],[3]])
        for v in [0,1,2,3,-1,4,"x",True,False,0.0,None]:
            self._ok(k.get_ingredient_table, (v,))


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main(verbosity=2)
