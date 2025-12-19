from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from starlette import status
from database import get_db
from domain.question import question_schema, question_crud
from domain.question.question_schema import Question
from domain.user.user_router import get_current_user
from models import User

router = APIRouter(
    prefix="/api/question",
)

@router.get("/list", response_model=question_schema.QuestionList)
def question_list(db: Session = Depends(get_db), page: int = 0, size: int = 10, keyword: str = '', search_type: str = ''):
    total, _questions_list = question_crud.get_question_list(db, skip=page*size, limit=size, keyword=keyword, search_type=search_type)
    return {
        'total': total,
        'question_list': _questions_list,
    }

@router.get("/detail/{question_id}", response_model=question_schema.Question)
def question_detail(question_id: int, db: Session = Depends(get_db), sort : str = Query("latest", enum=["latest", "popular"], description="Answer sort type")):
    question = question_crud.get_question(db, question_id, sort)
    return question

@router.post("/create", status_code=status.HTTP_204_NO_CONTENT)
def question_create(_question_create: question_schema.QuestionCreate,
                    db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    question_crud.create_question(db=db, question_create=_question_create, user=current_user)

@router.put("/update", status_code=status.HTTP_204_NO_CONTENT)
def question_update(_question_update: question_schema.QuestionUpdate,
                    db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    db_question = question_crud.get_question(db, _question_update.question_id)

    if not db_question:
        raise HTTPException(status_code=404, detail="Question not found")

    if current_user.id != db_question.user.id:
        raise HTTPException(status_code=403, detail="You are not authorized to perform this action")

    question_crud.update_question(db=db, db_question=db_question, question_update=_question_update)


@router.delete("/delete", status_code=status.HTTP_204_NO_CONTENT)
def question_delete(_question_delete: question_schema.QuestionDelete,
                    db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    db_question = question_crud.get_question(db, _question_delete.question_id)

    if not db_question:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Question not found")

    if current_user.id != db_question.user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are not authorized to perform this action")

    question_crud.delete_question(db=db, db_question=db_question)

@router.post("/vote", status_code=status.HTTP_204_NO_CONTENT)
def question_vote(_question_vote: question_schema.QuestionVote,
                  db: Session = Depends(get_db),
                  current_user: User = Depends(get_current_user)):
    db_question = question_crud.get_question(db, _question_vote.question_id)

    if not db_question:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Question not found")

    for user in db_question.voter:
        if user.id == current_user.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="already vote")

    question_crud.vote_question(db, db_question, current_user)

@router.post("/view/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def question_view(question_id: int, db : Session = Depends(get_db)):
    question_crud.increase_view_count(db, question_id)

