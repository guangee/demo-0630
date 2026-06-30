"""班级管理业务。"""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.clazz import SchoolClass
from app.models.student import StudentProfile
from app.schemas.clazz import ClassCreate, ClassInfo, ClassPageResult, ClassUpdate


def _to_class_info(cls: SchoolClass, student_count: int = 0) -> ClassInfo:
    """将 ORM 班级对象转换为 API 响应结构，附带当前班级学生人数。"""
    return ClassInfo(
        id=cls.id,
        name=cls.name,
        grade=cls.grade,
        major=cls.major,
        department=cls.department,
        student_count=student_count,
        created_at=cls.created_at,
    )


def list_classes(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    keyword: str | None = None,
) -> ClassPageResult:
    """
    分页查询班级列表。

    支持按班级名、年级、专业、院系关键词模糊搜索；
    每条记录额外统计该班级下的学生人数。
    """
    query = select(SchoolClass)
    count_query = select(func.count()).select_from(SchoolClass)

    if keyword:
        pattern = f"%{keyword.strip()}%"
        condition = or_(
            SchoolClass.name.like(pattern),
            SchoolClass.grade.like(pattern),
            SchoolClass.major.like(pattern),
            SchoolClass.department.like(pattern),
        )
        query = query.where(condition)
        count_query = count_query.where(condition)

    total = db.scalar(count_query) or 0
    classes = db.scalars(
        query.order_by(SchoolClass.id.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()

    items = []
    for cls in classes:
        count = db.scalar(
            select(func.count()).select_from(StudentProfile).where(StudentProfile.class_id == cls.id)
        ) or 0
        items.append(_to_class_info(cls, count))

    return ClassPageResult(items=items, total=total, page=page, page_size=page_size)


def get_class(db: Session, class_id: int) -> ClassInfo | None:
    """获取单个班级详情，不存在时返回 None。"""
    cls = db.get(SchoolClass, class_id)
    if cls is None:
        return None
    count = db.scalar(
        select(func.count()).select_from(StudentProfile).where(StudentProfile.class_id == cls.id)
    ) or 0
    return _to_class_info(cls, count)


def create_class(db: Session, payload: ClassCreate) -> SchoolClass:
    """
    新建班级。

    同一「年级 + 班级名」组合不允许重复，避免班级命名冲突。
    """
    exists = db.query(SchoolClass).filter(
        SchoolClass.name == payload.name,
        SchoolClass.grade == payload.grade,
    ).first()
    if exists:
        raise ValueError("同年级下已存在同名班级")

    cls = SchoolClass(**payload.model_dump())
    db.add(cls)
    db.commit()
    db.refresh(cls)
    return cls


def update_class(db: Session, class_id: int, payload: ClassUpdate) -> SchoolClass:
    """
    更新班级信息。

    若修改了年级或班级名，会重新校验同年级下是否已有同名班级。
    仅更新请求体中传入的字段（exclude_unset）。
    """
    cls = db.get(SchoolClass, class_id)
    if cls is None:
        raise ValueError("班级不存在")

    data = payload.model_dump(exclude_unset=True)
    if "name" in data or "grade" in data:
        name = data.get("name", cls.name)
        grade = data.get("grade", cls.grade)
        exists = db.query(SchoolClass).filter(
            SchoolClass.name == name,
            SchoolClass.grade == grade,
            SchoolClass.id != class_id,
        ).first()
        if exists:
            raise ValueError("同年级下已存在同名班级")

    for key, value in data.items():
        setattr(cls, key, value)
    db.commit()
    db.refresh(cls)
    return cls


def delete_class(db: Session, class_id: int) -> None:
    """
    删除班级。

    若班级下仍有学生（class_id 指向该班），则拒绝删除，防止数据 orphaned。
    """
    cls = db.get(SchoolClass, class_id)
    if cls is None:
        raise ValueError("班级不存在")

    count = db.scalar(
        select(func.count()).select_from(StudentProfile).where(StudentProfile.class_id == class_id)
    ) or 0
    if count > 0:
        raise ValueError("班级下仍有学生，无法删除")

    db.delete(cls)
    db.commit()
