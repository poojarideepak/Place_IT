from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List, Optional
from database import get_db
import models, schemas
from auth_utils import require_admin

router = APIRouter()

def _parse_pkg(salary_str):
    try: return float(str(salary_str).replace(" LPA","").replace("LPA","").strip())
    except: return 0.0

@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    total     = db.query(models.Student).count()
    placed    = db.query(models.Student).filter(models.Student.is_placed == True).count()
    companies = db.query(models.Company).count()
    jobs      = db.query(models.Job).filter(models.Job.is_active == True).count()
    apps      = db.query(models.Application).count()
    alumni_ct = db.query(models.Alumni).count()

    sel = db.query(models.Application, models.Job).join(models.Job).filter(models.Application.status == "Selected").all()
    pkgs = [_parse_pkg(j.salary) for _, j in sel if j.salary]
    al_pkgs = [a.package for a in db.query(models.Alumni).all() if a.package]
    all_pkgs = pkgs + al_pkgs

    avg_pkg     = round(sum(pkgs)/len(pkgs), 2) if pkgs else 0.0
    highest_pkg = round(max(all_pkgs), 2) if all_pkgs else 0.0

    byBranch = []
    for c in ["B.Com","BBA","BCA"]:
        t = db.query(models.Student).filter(models.Student.course == c).count()
        p = db.query(models.Student).filter(models.Student.course == c, models.Student.is_placed == True).count()
        if t: byBranch.append({"course": c, "total": t, "placed": p, "rate": round(p/t*100,1)})

    return {
        "total_students": total, "placed": placed, "unplaced": total-placed,
        "placement_rate": round(placed/total*100,1) if total else 0.0,
        "companies": companies, "jobs": jobs, "applications": apps,
        "alumni": alumni_ct, "all_time_placed": placed+alumni_ct,
        "avg_package": avg_pkg, "highest_package": highest_pkg,
        "branch_stats": byBranch
    }

@router.get("/placed-students", response_model=List[schemas.StudentPublic])
def placed_students(db: Session = Depends(get_db)):
    return db.query(models.Student).filter(models.Student.is_placed == True).all()

@router.get("/alumni", response_model=List[schemas.AlumniOut])
def get_alumni(batch: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(models.Alumni)
    if batch: q = q.filter(models.Alumni.batch == batch)
    return q.order_by(models.Alumni.batch.desc()).all()

@router.post("/alumni", response_model=schemas.AlumniOut, status_code=201)
def add_alumni(payload: schemas.AlumniCreate, current=Depends(require_admin), db: Session = Depends(get_db)):
    a = models.Alumni(**payload.model_dump())
    db.add(a); db.commit(); db.refresh(a)
    return a

@router.delete("/alumni/{aid}", response_model=schemas.MsgRes)
def del_alumni(aid: int, current=Depends(require_admin), db: Session = Depends(get_db)):
    a = db.query(models.Alumni).filter(models.Alumni.id == aid).first()
    if not a: raise HTTPException(status_code=404, detail="Not found.")
    db.delete(a); db.commit()
    return {"message": "Alumni deleted."}
