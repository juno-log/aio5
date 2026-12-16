import sys

import pandas as pd

print("파이썬 버전:", sys.version.split()[0])

scores = pd.DataFrame({"이름": ["민지", "현우", "서연"], "점수": [90, 85, 77]})
print(scores)
print("평균:", scores["점수"].mean())