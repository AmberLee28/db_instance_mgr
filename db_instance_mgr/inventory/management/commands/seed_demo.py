from django.core.management.base import BaseCommand

from inventory.models import Cluster, DatabaseInstance, Department


class Command(BaseCommand):
    help = "写入演示用的部门、集群和实例数据"

    def handle(self, *args, **options):
        ops, _ = Department.objects.get_or_create(
            code="ops", defaults={"name": "运维部"}
        )
        rd, _ = Department.objects.get_or_create(
            code="rd", defaults={"name": "研发部"}
        )

        ops_prod, _ = Cluster.objects.get_or_create(
            department=ops, name="prod-mysql"
        )
        rd_test, _ = Cluster.objects.get_or_create(
            department=rd, name="test-mysql"
        )

        demos = [
            {
                "cluster": ops_prod,
                "name": "order-mysql-01",
                "host": "127.0.0.1",
                "port": 3306,
                "username": "app_order",
                "password": "InitPass#2026",
                "status": DatabaseInstance.Status.ACTIVE,
            },
            {
                "cluster": ops_prod,
                "name": "order-mysql-02",
                "host": "127.0.0.1",
                "port": 3307,
                "username": "app_order",
                "password": "InitPass#2026",
                "status": DatabaseInstance.Status.ACTIVE,
            },
            {
                "cluster": rd_test,
                "name": "rd-mysql-01",
                "host": "127.0.0.1",
                "port": 3308,
                "username": "app_rd",
                "password": "InitPass#2026",
                "status": DatabaseInstance.Status.INACTIVE,
            },
        ]

        created = 0
        for item in demos:
            password = item.pop("password")
            obj, was_created = DatabaseInstance.objects.get_or_create(
                host=item["host"],
                port=item["port"],
                defaults={**item, "db_type": DatabaseInstance.DbType.MYSQL},
            )
            if was_created:
                obj.set_password(password)
                obj.save(update_fields=["password_encrypted"])
                created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"演示数据已就绪，新增实例 {created} 条。"
                " 127.0.0.1:3306 可用于探测成功，3307/3308 用于探测失败。"
            )
        )
