from django.db import migrations


USER_COLUMNS = (
    "id",
    "password",
    "last_login",
    "is_superuser",
    "username",
    "first_name",
    "last_name",
    "email",
    "is_staff",
    "is_active",
    "date_joined",
)


def copy_legacy_users(apps, schema_editor):
    connection = schema_editor.connection
    tables = set(connection.introspection.table_names())
    if "auth_user" not in tables or "accounts_user" not in tables:
        return

    quote = connection.ops.quote_name
    columns = ", ".join(quote(column) for column in USER_COLUMNS)
    target_columns = columns + ", " + quote("display_name")

    with connection.cursor() as cursor:
        cursor.execute(f"SELECT {columns} FROM {quote('auth_user')}")
        users = cursor.fetchall()
        placeholders = ", ".join(["%s"] * (len(USER_COLUMNS) + 1))
        insert_user = (
            f"INSERT INTO {quote('accounts_user')} "
            f"({target_columns}) VALUES ({placeholders})"
        )
        for user in users:
            cursor.execute(insert_user, (*user, ""))

        relations = (
            ("auth_user_groups", "accounts_user_groups"),
            ("auth_user_user_permissions", "accounts_user_user_permissions"),
        )
        for source_table, target_table in relations:
            if source_table not in tables or target_table not in tables:
                continue
            cursor.execute(
                f"SELECT user_id, {quote('group_id' if source_table.endswith('_groups') else 'permission_id')} "
                f"FROM {quote(source_table)}"
            )
            relations_to_copy = cursor.fetchall()
            relation_column = (
                "group_id" if source_table.endswith("_groups")
                else "permission_id"
            )
            insert_relation = (
                f"INSERT INTO {quote(target_table)} "
                f"(user_id, {quote(relation_column)}) VALUES (%s, %s)"
            )
            cursor.executemany(insert_relation, relations_to_copy)


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(copy_legacy_users, migrations.RunPython.noop),
    ]
