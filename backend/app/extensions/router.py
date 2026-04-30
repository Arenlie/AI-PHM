from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..auth import get_current_user, get_user_permissions
from ..models import ExtensionPage

router = APIRouter(prefix="/api/v1/extensions", tags=["extensions"])

@router.get("")
def list_extensions(db: Session = Depends(get_db), user=Depends(get_current_user)):
    perms = get_user_permissions(db, user)
    rows = db.query(ExtensionPage).filter_by(enabled=True).order_by(ExtensionPage.sort_order.asc()).all()
    ans = []
    for r in rows:
        if "*" in perms or r.required_permission in perms:
            ans.append({k: getattr(r, k) for k in ["code","name","icon","description","route","target","enabled","required_permission","sort_order"]})
    return ans
