import httpx

# 1) 타임아웃 - 5초 걸리는 주소에 1초 제한을 건다
try:
    httpx.get("https://httpbin.org/delay/5", timeout=1.0)
except httpx.TimeoutException:
    print("1) 시간 초과: 외부 서버가 제때 응답하지 않았습니다")

# 2) 상태 코드 오류 - 404를 예외로 바꾼다
try:
    response = httpx.get("https://httpbin.org/status/404", timeout=10.0)
    response.raise_for_status()
except httpx.HTTPStatusError as error:
    print("2) 응답은 왔지만 실패:", error.response.status_code)

# 3) 연결 실패 - 없는 주소
try:
    httpx.get("https://this-domain-does-not-exist-12345.com", timeout=5.0)
except httpx.ConnectError:
    print("3) 연결 실패: 주소를 찾을 수 없습니다")

print("세 가지 모두 프로그램이 죽지 않고 넘어갔습니다")
