from fastapi import APIRouter, Depends, HTTPException
from app.db import get_anon_client
from app.deps import CurrentUser, get_current_user
from app.schemas import ConversationOut, MyConversationCreate, ProfileResponse, ProfileUpdate, MessageOut, MessageCreate
from uuid import UUID

router = APIRouter(prefix="/me", tags=["me"])

#의존성 주입 - 사용자 정보 확인 기능
@router.get("")
def read_me(current_user: CurrentUser = Depends(get_current_user)):
    # 확인 끝남.
    return{"id": current_user.id,"email":current_user.email}

#사용자확인 > 토큰 > where 조건을 붙임(depends를 사용, eq 불필요)
@router.get("/conversations", response_model=list[ConversationOut])
def my_conversations(current_user: CurrentUser = Depends(get_current_user)):
    client = get_anon_client()
    client.postgrest.auth(current_user.token) #RLS

    # supabase select 호출, eq() 필요없음
    result = client.table('conversations').select('*').order('created_at', desc=True).execute()

    if not result.data:
            raise HTTPException(status_code=404, detail="대화를 찾을 수 없습니다")
    
    return result.data #supabase select result 

# profiles 테이블에서 본인 행을 조회하는 GET /me/profile을 만든다.
# 토큰으로 인증한다
# where id = ... 조건을 쓰지 않는다. RLS 정책이 행을 거르게 한다
# 응답에 id, username, created_at이 들어간다
# 힌트: GET /me는 토큰 검증 결과를 반환하고 profiles를 조회하지 않습니다. 이 문제에서는 my_conversations와 같은 방식으로 profiles를 조회합니다. 응답 모델을 하나 추가합니다.
@router.get("/profile", response_model=ProfileResponse)
def my_profile(current_user: CurrentUser = Depends(get_current_user)):
    client = get_anon_client()
    client.postgrest.auth(current_user.token)

    result = client.table("profiles").select("*").execute()

    if not result.data:
        raise HTTPException(status_code=404, detail="프로필을 찾을 수 없습니다")
    
    return result.data[0]


# PATCH /me/profile로 username을 바꾼다.
# 요구사항
# username은 2~30자로 제한한다
# 다른 사용자의 프로필은 수정할 수 없다
# 힌트: 다른 사용자의 프로필 수정은 실습 3의 update own profile 정책이 차단합니다. 이와 별도로 update()에는 .eq("id", 본인_id) 조건이 필요합니다. Supabase는 pg-safeupdate 확장으로 WHERE 절이 없는 UPDATE와 DELETE를 거부합니다. 조건이 없으면 UPDATE requires a WHERE clause 오류가 발생합니다.
# 확인: A의 토큰으로 {"username": "에이"} → 200, 바뀐 값. GET /me/profile로 다시 확인.
@router.patch("/profile", response_model=ProfileResponse)
def update_my_profile(payload: ProfileUpdate, current_user: CurrentUser = Depends(get_current_user)):
    client = get_anon_client()
    client.postgrest.auth(current_user.token)

    result = client.table("profiles").update({"username": payload.username}).eq("id", current_user.id).execute()

    if not result.data:
        raise HTTPException(status_code=404, detail="프로필을 찾을 수 없습니다")

    return result.data[0]

# POST /me/conversations를 만든다. user_id를 본문에 받지 않는다.
# 요구사항
# 요청 본문으로 제목만 받는다
# 소유자는 토큰으로 확인한 사용자로 지정한다
# 사용자 토큰으로 저장한다 (service_role을 사용하지 않는다)
# 힌트: user_id가 없는 요청 모델을 추가합니다. insert할 때 user_id에는 current_user.id를 사용합니다.

@router.post("/conversations", response_model=ConversationOut, status_code=201)
def insert_conversations(payload: MyConversationCreate, current_user: CurrentUser = Depends(get_current_user)):
    client = get_anon_client()
    client.postgrest.auth(current_user.token) 

    result = client.table("conversations").insert({"user_id": current_user.id, "title": payload.title}).execute()
    
    return result.data[0]


# 다른사람의 대화에 메시지를 추가할 시 거부
@router.post("/conversations/{conversation_id}/messages", response_model=MessageOut, status_code=201)
def create_my_message(
    conversation_id: UUID,
    payload: MessageCreate,
    current_user: CurrentUser = Depends(get_current_user),
):
    client = get_anon_client()
    client.postgrest.auth(current_user.token)
    try:
        result = (
            client.table("messages")
            .insert(
                {
                    "conversation_id": str(conversation_id),
                    "role": payload.role,
                    "content": payload.content,
                }
            )
            .execute()
        )
    except Exception:
        raise HTTPException(status_code=403, detail="이 대화에 접근할 수 없습니다")
    return result.data[0]