from fastapi import APIRouter, HTTPException
from app.db import get_anon_client
from app.schemas import LoginRequest, SignupRequest, TokenResponse

#라우터 생성
router = APIRouter(prefix="/auth", tags=['auth'])

#라우터에 앤드포인트 추가
# POST /auth/signup
@router.post('/signup', response_model=TokenResponse)
def signup(payload: SignupRequest):
    #supabase 회원가입호출 Client
    client = get_anon_client()
    # 가입요청
    try:
        result = client.auth.sign_up( 
            {
            'email': payload.email,
            'password': payload.password
            }
        ) #supabase에 가입요청

    #가입실패
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    #가입성공
    access_token =result.session.access_token  if result.session else None #supabase가 발급한 토큰
    return TokenResponse(
        access_token = access_token, 
        user_id= str(result.user.id),
        email= result.user.email
    )

# POST /auth/login
@router.post('/login', response_model=TokenResponse)
def login(payload: LoginRequest):
    client = get_anon_client()
    try:
        result = client.auth.sign_in_with_password(
            {"email": payload.email, "password": payload.password}
        )
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

    return TokenResponse(
        access_token=result.session.access_token,
        user_id=str(result.user.id),
        email=result.user.email,
    )
    return TokenResponse()