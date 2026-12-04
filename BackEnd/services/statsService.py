"""Nghiệp vụ thống kê cho Dashboard Nhà tuyển dụng & Admin (TRIS-115, TRIS-119)."""
from datetime import date, datetime, timedelta

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from models.application import Application
from models.catalog import Category
from models.company import Company
from models.job import Job
from models.report import JobReport
from models.role import ADMIN, CANDIDATE, RECRUITER, Role
from models.user import User
from schemas.sprint4 import (
    AdminDashboardOut,
    CategoryStatItem,
    ExpiringJobItem,
    PendingApplicationItem,
    RecruiterDashboardOut,
    RecruiterJobStatItem,
)
from services import companyService, notificationService


def get_recruiter_dashboard(db: Session, recruiter: User, trigger_alerts: bool = True) -> RecruiterDashboardOut:
    """Thống kê tổng quan & cảnh báo cho Nhà tuyển dụng (TRIS-115, 103, 107)."""
    company = companyService.get_or_create_company(db, recruiter)
    if trigger_alerts:
        notificationService.generate_recruiter_alerts(db, recruiter)

    jobs = list(
        db.scalars(select(Job).where(Job.company_id == company.id).order_by(Job.created_at.desc(), Job.id.desc())).all()
    )
    apps = list(
        db.scalars(
            select(Application)
            .join(Job, Application.job_id == Job.id)
            .where(Job.company_id == company.id)
            .order_by(Application.applied_at.desc(), Application.id.desc())
        ).all()
    )

    today = date.today()
    soon_limit = today + timedelta(days=7)
    overdue_cutoff = datetime.now() - timedelta(days=3)

    expiring_soon: list[ExpiringJobItem] = []
    for j in jobs:
        if j.status == "APPROVED" and j.deadline and today <= j.deadline <= soon_limit:
            expiring_soon.append(
                ExpiringJobItem(
                    job_id=j.id,
                    title=j.title,
                    deadline=j.deadline,
                    days_left=(j.deadline - today).days,
                    status=j.status,
                )
            )
    expiring_soon.sort(key=lambda x: x.days_left)

    overdue_applications: list[PendingApplicationItem] = []
    apps_by_job: dict[int, list[Application]] = {}
    cnt = {
        "SUBMITTED": 0,
        "VIEWED": 0,
        "INTERVIEW": 0,
        "HIRED": 0,
        "REJECTED": 0,
        "WITHDRAWN": 0,
    }
    for a in apps:
        cnt[a.status] = cnt.get(a.status, 0) + 1
        apps_by_job.setdefault(a.job_id, []).append(a)
        if a.status in ("SUBMITTED", "VIEWED") and a.applied_at and a.applied_at < overdue_cutoff:
            days_waiting = max(3, (datetime.now() - a.applied_at).days)
            overdue_applications.append(
                PendingApplicationItem(
                    application_id=a.id,
                    job_id=a.job_id,
                    job_title=a.job.title if a.job else f"Tin #{a.job_id}",
                    candidate_name=a.candidate.full_name if a.candidate else f"Ứng viên #{a.candidate_id}",
                    status=a.status,
                    applied_at=a.applied_at,
                    days_waiting=days_waiting,
                )
            )
    overdue_applications.sort(key=lambda x: x.days_waiting, reverse=True)

    job_stats: list[RecruiterJobStatItem] = []
    for j in jobs:
        j_apps = apps_by_job.get(j.id, [])
        job_stats.append(
            RecruiterJobStatItem(
                job_id=j.id,
                title=j.title,
                status=j.status,
                deadline=j.deadline,
                view_count=j.view_count or 0,
                total_applications=sum(1 for a in j_apps if a.status != "WITHDRAWN"),
                pending_count=sum(1 for a in j_apps if a.status in ("SUBMITTED", "VIEWED")),
                interview_count=sum(1 for a in j_apps if a.status == "INTERVIEW"),
                hired_count=sum(1 for a in j_apps if a.status == "HIRED"),
                rejected_count=sum(1 for a in j_apps if a.status == "REJECTED"),
            )
        )

    total_apps = sum(1 for a in apps if a.status != "WITHDRAWN")
    hired_rate = round(100.0 * cnt["HIRED"] / total_apps, 2) if total_apps > 0 else 0.0

    return RecruiterDashboardOut(
        total_jobs=len(jobs),
        active_jobs=sum(1 for j in jobs if j.status == "APPROVED"),
        pending_jobs=sum(1 for j in jobs if j.status == "PENDING"),
        closed_jobs=sum(1 for j in jobs if j.status == "CLOSED"),
        total_views=sum((j.view_count or 0) for j in jobs),
        total_applications=total_apps,
        cnt_submitted=cnt["SUBMITTED"],
        cnt_viewed=cnt["VIEWED"],
        cnt_interview=cnt["INTERVIEW"],
        cnt_hired=cnt["HIRED"],
        cnt_rejected=cnt["REJECTED"],
        cnt_withdrawn=cnt["WITHDRAWN"],
        hired_rate_pct=hired_rate,
        expiring_soon=expiring_soon,
        overdue_applications=overdue_applications,
        job_stats=job_stats,
    )


def get_admin_dashboard(db: Session) -> AdminDashboardOut:
    """Thống kê toàn hệ thống cho Admin Dashboard (TRIS-119)."""
    total_users = db.scalar(select(func.count(User.id))) or 0
    total_candidates = db.scalar(select(func.count(User.id)).join(Role).where(Role.code == CANDIDATE)) or 0
    total_recruiters = db.scalar(select(func.count(User.id)).join(Role).where(Role.code == RECRUITER)) or 0
    total_admins = db.scalar(select(func.count(User.id)).join(Role).where(Role.code == ADMIN)) or 0
    verified_users = db.scalar(select(func.count(User.id)).where(User.email_verified_at.is_not(None))) or 0
    active_users = db.scalar(select(func.count(User.id)).where(User.is_active.is_(True))) or 0
    locked_users = total_users - active_users

    total_jobs = db.scalar(select(func.count(Job.id))) or 0
    jobs_pending = db.scalar(select(func.count(Job.id)).where(Job.status == "PENDING")) or 0
    jobs_approved = db.scalar(select(func.count(Job.id)).where(Job.status == "APPROVED")) or 0
    jobs_rejected = db.scalar(select(func.count(Job.id)).where(Job.status == "REJECTED")) or 0
    jobs_hidden = db.scalar(select(func.count(Job.id)).where(Job.status == "HIDDEN")) or 0
    jobs_closed = db.scalar(select(func.count(Job.id)).where(Job.status == "CLOSED")) or 0

    total_applications = db.scalar(select(func.count(Application.id))) or 0
    app_submitted = db.scalar(select(func.count(Application.id)).where(Application.status == "SUBMITTED")) or 0
    app_viewed = db.scalar(select(func.count(Application.id)).where(Application.status == "VIEWED")) or 0
    app_interview = db.scalar(select(func.count(Application.id)).where(Application.status == "INTERVIEW")) or 0
    app_hired = db.scalar(select(func.count(Application.id)).where(Application.status == "HIRED")) or 0
    app_rejected = db.scalar(select(func.count(Application.id)).where(Application.status == "REJECTED")) or 0

    open_reports = db.scalar(select(func.count(JobReport.id)).where(JobReport.status == "OPEN")) or 0
    total_reports = db.scalar(select(func.count(JobReport.id))) or 0

    # Thống kê theo ngành nghề (SQL GROUP BY thay vì nạp toàn bộ bảng vào RAM)
    categories = list(db.scalars(select(Category).order_by(Category.id)).all())

    job_agg_rows = db.execute(
        select(
            Job.category_id,
            func.count(Job.id),
            func.sum(case((Job.status == "APPROVED", 1), else_=0)),
        ).group_by(Job.category_id)
    ).all()
    job_agg = {row[0]: (int(row[1] or 0), int(row[2] or 0)) for row in job_agg_rows}

    app_agg_rows = db.execute(
        select(
            Job.category_id,
            func.count(Application.id),
            func.sum(case((Application.status == "HIRED", 1), else_=0)),
        )
        .join(Job, Application.job_id == Job.id)
        .group_by(Job.category_id)
    ).all()
    app_agg = {row[0]: (int(row[1] or 0), int(row[2] or 0)) for row in app_agg_rows}

    cat_stats: list[CategoryStatItem] = []
    for cat in categories:
        tot_j, act_j = job_agg.get(cat.id, (0, 0))
        tot_a, tot_h = app_agg.get(cat.id, (0, 0))
        cat_stats.append(
            CategoryStatItem(
                category_id=cat.id,
                category_name=cat.name,
                total_jobs=tot_j,
                active_jobs=act_j,
                total_applications=tot_a,
                total_hired=tot_h,
            )
        )

    return AdminDashboardOut(
        total_users=total_users,
        total_candidates=total_candidates,
        total_recruiters=total_recruiters,
        total_admins=total_admins,
        verified_users=verified_users,
        active_users=active_users,
        locked_users=locked_users,
        total_jobs=total_jobs,
        jobs_pending=jobs_pending,
        jobs_approved=jobs_approved,
        jobs_rejected=jobs_rejected,
        jobs_hidden=jobs_hidden,
        jobs_closed=jobs_closed,
        total_applications=total_applications,
        app_submitted=app_submitted,
        app_viewed=app_viewed,
        app_interview=app_interview,
        app_hired=app_hired,
        app_rejected=app_rejected,
        open_reports=open_reports,
        total_reports=total_reports,
        category_stats=cat_stats,
    )
