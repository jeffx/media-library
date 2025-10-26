from fastapi import APIRouter
router = APIRouter(prefix='/copies', tags=['copies'])
@router.get('')
def list_copies():
    return []
