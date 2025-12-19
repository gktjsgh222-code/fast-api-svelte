from datetime import datetime
from sqlalchemy import and_, func
from domain.free.free_schema import FreeCreate, FreeUpdate
from models import Question, User, Answer, Category
from sqlalchemy.orm import Session

def get_free_list(db:Session, skip: int = 0, limit: int = 10, keyword: str = '', search_type: str = ''):
    free_list = db.query(Question).join(Category).filter(Category.code == 'FREE')

    if keyword:
        search = '%%{}%%'.format(keyword)
        sub_query = db.query(Answer.question_id, Answer.content, User.username) \
                    .outerjoin(User, and_(Answer.user_id == User.id)).subquery()

        if search_type == 'all':
            free_list = free_list.outerjoin(User).outerjoin(sub_query, and_(sub_query.c.question_id == Question.id)) \
                        .filter(Question.subject.ilike(search) |
                                Question.content.ilike(search) |
                                User.username.ilike(search) |
                                sub_query.c.content.ilike(search) |
                                sub_query.c.username.ilike(search)
                        )

        elif search_type == "subject" :
            free_list = free_list.filter(Question.subject.ilike(search))

        elif search_type == "content" :
            free_list = free_list.filter(Question.content.ilike(search))

        elif search_type == "answer" :
            free_list = free_list.outerjoin(sub_query, and_(sub_query.c.question_id == Question.id)).filter(sub_query.c.content.ilike(search))

        elif search_type == "username" :
            free_list = free_list.outerjoin(User).filter(User.username == keyword)

    total = free_list.distinct().count()
    free_list = free_list.order_by(Question.create_date.desc()).offset(skip).limit(limit).distinct().all()

    return total, free_list

def get_free(db:Session, question_id: int, sort : str = "latest"):
    question = db.query(Question).get(question_id)
    answers = db.query(Answer).filter(Answer.question_id == question_id)

    if sort == "latest":
        answers = answers.order_by(Answer.create_date.desc())

    elif sort == "earliest":
        answers = answers.order_by(Answer.create_date.asc())

    else :
        answers = (answers.outerjoin(Answer.voter).group_by(Answer.id).order_by(func.count(User.id).desc(), Answer.create_date.desc()))

    question.answers = answers.all()

    return question

def create_free(db:Session, free_create: FreeCreate, user: User):
    category = db.query(Category).filter(Category.code == free_create.category_code).one()

    db_free = Question(subject=free_create.subject, content=free_create.content, create_date=datetime.now(), user=user, category=category)
    db.add(db_free)
    db.commit()

def update_free(db:Session, db_free: Question, free_update: FreeUpdate):
    db_free.subject = free_update.subject
    db_free.content = free_update.content
    db_free.modify_date = datetime.now()
    db.add(db_free)
    db.commit()

def delete_free(db:Session, db_free: Question):
    db.delete(db_free)
    db.commit()

def vote_free(db:Session, db_free: Question, db_user: User):
    db_free.voter.append(db_user)
    db.commit()

def increase_view_count(db:Session, free_id: int):
    free = db.query(Question).get(free_id)
    free.view_count += 1
    db.commit()