"""Import hết model để SQLAlchemy biết các bảng và quan hệ giữa chúng."""
from models.application import Application, ApplicationStatusHistory  # noqa: F401
from models.candidateProfile import CandidateProfile  # noqa: F401
from models.candidateResume import CandidateCV, Education, Experience, Skill  # noqa: F401
from models.catalog import Category, Location  # noqa: F401
from models.company import Company  # noqa: F401
from models.job import Job, JobModeration, JobPosition, JobRequirement  # noqa: F401
from models.loginAttempt import LoginAttempt  # noqa: F401
from models.notification import Notification  # noqa: F401
from models.report import JobReport  # noqa: F401
from models.role import Role  # noqa: F401
from models.savedJob import SavedJob  # noqa: F401
from models.token import EmailVerificationToken, PasswordResetToken, RefreshToken  # noqa: F401
from models.user import User  # noqa: F401
