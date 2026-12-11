<h1 align="center">🐍 Python 기초 실습</h1>
<p align="center">Jupyter Notebook으로 문법을 익히고, PowerShell에서 첫 Python 스크립트를 실행합니다.</p>

---

## 학습 순서

| 주제 | 노트북 | 실습 내용 |
| --- | --- | --- |
| 첫 실행과 입출력 | [start.ipynb](start.ipynb) | 변수, 문자열 포매팅, 입력과 출력, 간식 관리 |
| 자료구조와 조건문 | [python_structure.ipynb](python_structure.ipynb) | 자료구조 정리, `if` 문, 조건부 표현식, 계산기 |
| 딕셔너리 | [dictionary.ipynb](dictionary.ipynb) | 키와 값 조회, 추가·수정·삭제, `get()`과 `items()` |
| 튜플 | [tupl.ipynb](tupl.ipynb) | 튜플과 리스트 비교, 패킹과 언패킹 |
| 집합 | [set.ipynb](set.ipynb) | 중복 제거, 합집합·교집합·차집합 |
| 반복문 | [loop.ipynb](loop.ipynb) | `for`, `while`, 시퀀스 순회, 리스트 컴프리헨션 |
| 함수 | [functions.ipynb](functions.ipynb) | 기본값과 가변 인자, `lambda`와 `map()` |
| 클래스 | [class.ipynb](class.ipynb) | 클래스와 인스턴스, 생성자, 클래스 변수와 메서드 |
| 예외 처리 | [exception.ipynb](exception.ipynb) | `try`·`except`, 트레이스백 읽기 |

## 빠른 시작

**1. 가상환경과 패키지 준비**

저장소 루트에서 PowerShell을 열고 아래 명령을 실행합니다. 기존 `.venv`가 있다면 가상환경 생성 줄을 건너뜁니다. 노트북은 Python 3.15.2 환경에서 작성됐으며, 사용하는 패키지는 [requirements.txt](requirements.txt)에 있습니다.

```powershell
cd python-basic
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**2. VS Code에서 노트북 실행**

[start.ipynb](start.ipynb)를 열고 커널로 `.venv`를 선택한 뒤, 위에서부터 셀을 실행합니다.

> [!TIP]
> `input()`을 만나는 셀에서는 값을 입력하고 Enter를 눌러야 실행이 이어집니다.

## 터미널 실습

- [start.py](start.py) · Python 버전과 실행 경로를 확인하고, 입력한 나이를 출력합니다.
- [main.py](main.py) · [calc.py](calc.py)의 `add()`를 가져와 `10 + 5`의 결과인 `15`를 출력합니다.

```powershell
.\.venv\Scripts\python.exe start.py
.\.venv\Scripts\python.exe main.py
```
