from sqlalchemy.orm import Session
from datetime import datetime
from domain.comment.comment_schema import CommentCreate
from models import Comment, Answer, User


def get_comments(db: Session, answer_id : int):
    return db.query(Comment).filter(Comment.answer_id == answer_id).order_by(Comment.create_date.asc()).all()

def create_comment(db: Session, answer: Answer, comment_create: CommentCreate, user: User):

    db_comment = Comment(answer=answer,
                       content=comment_create.content,
                       create_date=datetime.now(),
                       user=user)

    db.add(db_comment)
    db.commit()