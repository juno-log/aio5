from dataclasses import dataclass
from fastapi import Header, HTTPException, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.db import get_anon_client

bearer_scheme = HTTPBearer()

@dataclass
class CurrentUser:
    id: str
    email: str
    token: str

# 공통모듈 : 요청의 들어 있는 헤더 정보 중에서 인증값을 추출해서 현재 사용자 정보 객체를 생성
# def get_current_user(authorization: str = Header(...)) -> CurrentUser:
#     if not authorization.startswith("Bearer "):
#         raise HTTPException(status_code=401, detail="Bearer 토큰이 필요합니다")
    # token = authorization.removeprefix("Bearer ") #토큰부분만 잘라낸다
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> CurrentUser:
    # "Bearer " 접두어는 HTTPBearer 가 이미 떼어냈다.
    # 헤더가 없거나 형식이 틀리면 여기 오기 전에 401 로 막힌다.
   
    token = credentials.credentials
    # 있으면 토큰을 꺼내서 supabase에서 확인한다
    client = get_anon_client()
    try:
        #auth.user table에서 토큰의 사용자 정보를 반환
        result = client.auth.get_user(token)
    except Exception:
        raise HTTPException(status_code=401, detail='유효한 토큰을 입력하세요.')
    return CurrentUser(id=str(result.user.id), email=result.user.email, token=token)