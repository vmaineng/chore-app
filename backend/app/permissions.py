from enum import StrEnum


class Permission(StrEnum):
    CHORES_READ = "chores:read"
    CHORES_WRITE = "chores:write"
    RULES_WRITE = "rules:write"
    USERS_MANAGE = "users:manage"
    COMPLETIONS_SUBMIT = "completions:submit"
    COMPLETIONS_APPROVE = "completions:approve"


ROLE_PERMISSIONS: dict[str, set[Permission]] = {
    "admin": {
        Permission.CHORES_READ,
        Permission.CHORES_WRITE,
        Permission.RULES_WRITE,
        Permission.USERS_MANAGE,
        Permission.COMPLETIONS_APPROVE,
    },
    "kid": {
        Permission.CHORES_READ,
        Permission.COMPLETIONS_SUBMIT,
    },
}