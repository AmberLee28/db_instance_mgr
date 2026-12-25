from rest_framework import serializers

from inventory.models import Cluster, DatabaseInstance, Department, PasswordRotationLog


class DepartmentSerializer(serializers.ModelSerializer):
    cluster_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Department
        fields = ["id", "name", "code", "cluster_count", "created_at", "updated_at"]
        read_only_fields = ["id", "cluster_count", "created_at", "updated_at"]

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("部门名称不能为空")
        return value

    def validate_code(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("部门编码不能为空")
        return value


class ClusterSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)
    instance_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Cluster
        fields = [
            "id",
            "name",
            "department",
            "department_name",
            "instance_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "department_name",
            "instance_count",
            "created_at",
            "updated_at",
        ]

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("集群名称不能为空")
        return value


class DatabaseInstanceSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=False)
    cluster_name = serializers.CharField(source="cluster.name", read_only=True)
    department = serializers.IntegerField(source="cluster.department_id", read_only=True)
    department_name = serializers.CharField(source="cluster.department.name", read_only=True)
    has_password = serializers.SerializerMethodField()

    class Meta:
        model = DatabaseInstance
        fields = [
            "id",
            "name",
            "cluster",
            "cluster_name",
            "department",
            "department_name",
            "db_type",
            "host",
            "port",
            "username",
            "password",
            "has_password",
            "status",
            "last_rotated_at",
            "last_probe_ok",
            "last_probe_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "cluster_name",
            "department",
            "department_name",
            "has_password",
            "last_rotated_at",
            "last_probe_ok",
            "last_probe_at",
            "created_at",
            "updated_at",
        ]

    def get_has_password(self, obj):
        return bool(obj.password_encrypted)

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("实例名称不能为空")
        return value

    def validate_host(self, value):
        value = value.strip()
        if "://" in value or "/" in value:
            raise serializers.ValidationError("host 不能包含协议或路径")
        return value

    def validate_username(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("账号不能为空")
        return value

    def validate(self, attrs):
        if self.instance is None and not attrs.get("password"):
            raise serializers.ValidationError({"password": "创建实例时必须提供密码"})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        instance = DatabaseInstance(**validated_data)
        instance.set_password(password)
        instance.save()
        return instance

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class PasswordRotationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = PasswordRotationLog
        fields = [
            "id",
            "instance",
            "success",
            "target_rotated",
            "error_message",
            "rotated_at",
        ]
        read_only_fields = fields
