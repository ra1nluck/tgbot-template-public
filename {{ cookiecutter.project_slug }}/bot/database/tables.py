from piccolo.columns.column_types import BigInt, Timestamp, Varchar
from piccolo.table import Table


class User(Table, tablename="users"):
    user_id = BigInt(unique=True)
    username = Varchar(null=True)
    first_name = Varchar(null=True)
    last_name = Varchar(null=True)
    joined_at = Timestamp()
    last_action_at = Timestamp()
