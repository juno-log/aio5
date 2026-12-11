# 표준출력 확인하기
# print('hello0')
# print('hello1')
# print('hello2')
print('hello3')
print(3*4)


# 파이썬 실행환경 버전 확인하기
import sys

print("Hello, Python!")
print("Python 버전:", sys.version)
print("실행 파일:", sys.executable)

# 변수 선언
name = 'Alice' # 고객이름
#나이 입력받기
age = int(input("나이를 입력하세요: "))
print(age)

def calculate_sum(a, b):
    result = a + b    # 들여쓰기된 코드 블록
    return result     # 같은 레벨의 들여쓰기

    if result > 0:
        print("양수입니다")    # if문 내부의 들여쓰기된 코드