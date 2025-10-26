from fastapi import APIRouter
router = APIRouter(prefix='/lookup', tags=['lookup'])
@router.get('/media-types')
def list_media_types():
    return []
