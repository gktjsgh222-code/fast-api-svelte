from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from starlette import status
from database import get_db
from domain.free import free_schema, free_crud
from domain.user.user_router import get_current_user
from models import User

router = APIRouter(
    prefix="/api/free",
)

@router.get("/list", response_model=free_schema.FreeList)
def free_list(db: Session = Depends(get_db), page: int = 0, size: int = 10, keyword: str = '', search_type: str = ''):
    total, _frees_list = free_crud.get_free_list(db, skip=page*size, limit=size, keyword=keyword, search_type=search_type)

    return {
        'total': total,
        'free_list': _frees_list,
    }

@router.get("/detail/{free_id}", response_model=free_schema.Free)
def free_detail(free_id: int, db: Session = Depends(get_db), sort : str = Query("latest", enum=["latest", "popular"], description="Answer sort type")):
    free = free_crud.get_free(db, free_id, sort)
    return free

@router.post("/create", status_code=status.HTTP_204_NO_CONTENT)
def free_create(_free_create: free_schema.FreeCreate,
                    db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    free_crud.create_free(db=db, free_create=_free_create, user=current_user)

@router.put("/update", status_code=status.HTTP_204_NO_CONTENT)
def free_update(_free_update: free_schema.FreeUpdate,
                    db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    db_free = free_crud.get_free(db, _free_update.free_id)

    if not db_free:
        raise HTTPException(status_code=404, detail="not found")

    if current_user.id != db_free.user.id:
        raise HTTPException(status_code=403, detail="You are not authorized to perform this action")

    free_crud.update_free(db=db, db_free=db_free, free_update=_free_update)


@router.delete("/delete", status_code=status.HTTP_204_NO_CONTENT)
def free_delete(_free_delete: free_schema.FreeDelete,
                    db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    db_free = free_crud.get_free(db, _free_delete.free_id)

    if not db_free:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="not found")

    if current_user.id != db_free.user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are not authorized to perform this action")

    free_crud.delete_free(db=db, db_free=db_free)

@router.post("/vote", status_code=status.HTTP_204_NO_CONTENT)
def free_vote(_free_vote: free_schema.FreeVote,
                  db: Session = Depends(get_db),
                  current_user: User = Depends(get_current_user)):
    db_free = free_crud.get_free(db, _free_vote.free_id)

    if not db_free:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="not found")

    for user in db_free.voter:
        if user.id == current_user.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="already vote")

    free_crud.vote_free(db, db_free, current_user)

@router.post("/view/{free_id}", status_code=status.HTTP_204_NO_CONTENT)
def free_view(free_id: int, db : Session = Depends(get_db)):
    free_crud.increase_view_count(db, free_id)

