from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from starlette import status
from database import get_db
from domain.answer import answer_crud
from domain.comment import comment_schema, comment_crud
from domain.user.user_router import get_current_user
from models import User

router = APIRouter(
    prefix="/api/comment",
)

@router.get("/{answer_id}", response_model=list[comment_schema.Comment])
def comment_detail(answer_id: int, db: Session = Depends(get_db)):
    comments = comment_crud.get_comments(db, answer_id=answer_id)

    return comments

@router.post("/create/{answer_id}", status_code=status.HTTP_204_NO_CONTENT)
def answer_create(answer_id: int,
                  _comment_create: comment_schema.CommentCreate,
                  db: Session = Depends(get_db),
                  current_user: User =  Depends(get_current_user)):

    #create comment
    answer = answer_crud.get_answer(db, answer_id=answer_id)
    if not answer:
        raise HTTPException(status_code=404, detail="Answer not found")

    comment_crud.create_comment(db, answer=answer,
                              comment_create=_comment_create,
                              user=current_user)