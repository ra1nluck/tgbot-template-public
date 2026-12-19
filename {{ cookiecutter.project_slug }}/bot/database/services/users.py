from datetime import datetime

from database.tables import User


class Users:
    async def register_activity(
        self,
        user_id: int,
        username: str | None,
        first_name: str | None,
        last_name: str | None,
    ) -> tuple[User, bool]:
        """Создаёт пользователя или обновляет его профиль и время последнего действия.

        Возвращает пользователя и флаг «создан сейчас».
        """
        now = datetime.now()
        user = await User.objects().get(User.user_id == user_id)

        if user is None:
            user = User(
                user_id=user_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
                joined_at=now,
                last_action_at=now,
            )
            await user.save()
            return user, True

        user.username = username
        user.first_name = first_name
        user.last_name = last_name
        user.last_action_at = now
        await user.save([User.username, User.first_name, User.last_name, User.last_action_at])
        return user, False
