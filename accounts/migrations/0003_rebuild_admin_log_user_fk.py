from django.db import migrations


LOG_COLUMNS = (
    "id",
    "action_time",
    "object_id",
    "object_repr",
    "action_flag",
    "change_message",
    "content_type_id",
    "user_id",
)


def rebuild_admin_log_user_fk(apps, schema_editor):
    log_entry = apps.get_model("admin", "LogEntry")
    connection = schema_editor.connection
    table_name = log_entry._meta.db_table
    quote = connection.ops.quote_name
    columns = ", ".join(quote(column) for column in LOG_COLUMNS)

    with connection.cursor() as cursor:
        cursor.execute(f"SELECT {columns} FROM {quote(table_name)}")
        entries = cursor.fetchall()

    schema_editor.delete_model(log_entry)
    schema_editor.create_model(log_entry)

    placeholders = ", ".join(["%s"] * len(LOG_COLUMNS))
    insert_sql = (
        f"INSERT INTO {quote(table_name)} ({columns}) "
        f"VALUES ({placeholders})"
    )
    with connection.cursor() as cursor:
        cursor.executemany(insert_sql, entries)


def remap_legacy_user_permissions(apps, schema_editor):
    database = schema_editor.connection.alias
    ContentType = apps.get_model("contenttypes", "ContentType")
    Permission = apps.get_model("auth", "Permission")
    Group = apps.get_model("auth", "Group")
    User = apps.get_model("accounts", "User")

    legacy_type = ContentType.objects.using(database).filter(
        app_label="auth",
        model="user",
    ).first()
    if legacy_type is None:
        return
    account_type, _ = ContentType.objects.using(database).get_or_create(
        app_label="accounts",
        model="user",
        defaults={"name": "user"},
    )

    user_permissions = User._meta.get_field(
        "user_permissions"
    ).remote_field.through
    group_permissions = Group._meta.get_field(
        "permissions"
    ).remote_field.through
    old_permissions = list(
        Permission.objects.using(database).filter(
            content_type_id=legacy_type.pk
        )
    )

    for old_permission in old_permissions:
        new_permission, _ = Permission.objects.using(database).get_or_create(
            content_type_id=account_type.pk,
            codename=old_permission.codename,
            defaults={"name": old_permission.name},
        )
        for through, source_field in (
            (user_permissions, "user_id"),
            (group_permissions, "group_id"),
        ):
            linked_ids = list(
                through.objects.using(database).filter(
                    permission_id=old_permission.pk
                ).values_list(source_field, flat=True)
            )
            for linked_id in linked_ids:
                through.objects.using(database).get_or_create(
                    **{
                        source_field: linked_id,
                        "permission_id": new_permission.pk,
                    }
                )
            through.objects.using(database).filter(
                permission_id=old_permission.pk
            ).delete()
        old_permission.delete(using=database)


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0002_copy_legacy_users"),
        ("admin", "0003_logentry_add_action_flag_choices"),
    ]

    operations = [
        migrations.RunPython(
            rebuild_admin_log_user_fk,
            migrations.RunPython.noop,
        ),
        migrations.RunPython(
            remap_legacy_user_permissions,
            migrations.RunPython.noop,
        ),
    ]
