import time
for i in range(5):
    print(f"flush=False 진행 {i + 1}/5", flush=True)
    time.sleep(1)

print("\n비교 완료")
