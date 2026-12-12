from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import PasswordHasher
from app.domain.enums import LegalDocumentCode, RoleCode
from app.models import LegalDocument, Role, User

DEFAULT_ROLES = (
    (RoleCode.ADMIN, "Administrador", "Full access, including user management"),
    (RoleCode.EDITOR, "Editor", "Manages contact requests, blog posts and products"),
)

DEFAULT_LEGAL_DOCUMENTS = (
    (LegalDocumentCode.TERMS, "Términos y condiciones"),
    (LegalDocumentCode.PRIVACY, "Política de privacidad"),
)


def seed_database(session: Session, settings: Settings) -> None:
    roles = {role.code: role for role in session.query(Role).all()}
    for code, name, description in DEFAULT_ROLES:
        if code.value not in roles:
            roles[code.value] = Role(code=code.value, name=name, description=description)
            session.add(roles[code.value])

    for code, title in DEFAULT_LEGAL_DOCUMENTS:
        if not session.query(LegalDocument).filter_by(code=code).first():
            session.add(LegalDocument(code=code, title=title, body=""))

    admin_email = settings.first_admin_email.lower()
    if not session.query(User).filter_by(email=admin_email).first():
        session.add(
            User(
                full_name=settings.first_admin_full_name,
                email=admin_email,
                password_hash=PasswordHasher(settings.bcrypt_rounds).hash(
                    settings.first_admin_password
                ),
                role=roles[RoleCode.ADMIN.value],
                is_active=True,
            )
        )
    session.commit()
