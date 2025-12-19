from datetime import datetime
from sqlalchemy import and_, func
from domain.question.question_schema import QuestionCreate, QuestionUpdate
from models import Question, User, Answer, Category
from sqlalchemy.orm import Session

def get_question_list(db:Session, skip: int = 0, limit: int = 10, keyword: str = '', search_type: str = ''):
    question_list = db.query(Question).join(Category).filter(Category.code == 'QNA')

    if keyword:
        search = '%%{}%%'.format(keyword)

        sub_query = db.query(Answer.question_id, Answer.content, User.username).outerjoin(User, and_(Answer.user_id == User.id)).subquery()

        if search_type == "all" :
            question_list = question_list.outerjoin(User).outerjoin(sub_query, and_(sub_query.c.question_id == Question.id)) \
                           .filter(Question.subject.ilike(search) |
                                Question.content.ilike(search) |
                                User.username.ilike(search) |
                                sub_query.c.content.ilike(search) |
                                sub_query.c.username.ilike(search)
                            )

        elif search_type == "subject" :
            question_list = question_list.filter(Question.subject.ilike(search))

        elif search_type == "content" :
            question_list = question_list.filter(Question.content.ilike(search))

        elif search_type == "answer" :
            question_list = question_list.outerjoin(sub_query, and_(sub_query.c.question_id == Question.id)).filter(sub_query.c.content.ilike(search))

        elif search_type == "username" :
            question_list = question_list.outerjoin(User).filter(User.username == keyword)

    total = question_list.distinct().count()
    question_list = question_list.order_by(Question.create_date.desc()).offset(skip).limit(limit).distinct().all()

    return total, question_list

def get_question(db:Session, question_id: int, sort : str = "latest"):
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

def create_question(db:Session, question_create: QuestionCreate, user: User):
    category = db.query(Category).filter(Category.code == question_create.category_code).one()

    db_question = Question(subject=question_create.subject, content=question_create.content, create_date=datetime.now(), user=user, category=category)
    db.add(db_question)
    db.commit()

def update_question(db:Session, db_question: Question, question_update: QuestionUpdate):
    db_question.subject = question_update.subject
    db_question.content = question_update.content
    db_question.modify_date = datetime.now()
    db.add(db_question)
    db.commit()

def delete_question(db:Session, db_question: Question):
    db.delete(db_question)
    db.commit()

def vote_question(db:Session, db_question: Question, db_user: User):
    db_question.voter.append(db_user)
    db.commit()

def increase_view_count(db:Session, question_id: int):
    question = db.query(Question).get(question_id)
    question.view_count += 1
    db.commit()