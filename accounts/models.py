from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager


class UserManager(BaseUserManager):
    """カスタムユーザーマネージャー"""
    
    def create_user(self, email, password=None, **extra_fields):
        """通常ユーザーを作成"""
        if not email:
            raise ValueError('メールアドレスは必須です')
        email = self.normalize_email(email)
        # usernameがextra_fieldsにない場合はemailを使用
        if 'username' not in extra_fields:
            extra_fields['username'] = email
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """スーパーユーザーを作成"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('user_type', 'internal')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('スーパーユーザーはis_staff=Trueである必要があります')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('スーパーユーザーはis_superuser=Trueである必要があります')
        
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """カスタムユーザーモデル"""
    USER_TYPE_CHOICES = [
        ('internal', '社内ユーザー'),
        ('supplier', 'サプライヤー'),
    ]
    
    email = models.EmailField('メールアドレス', unique=True)
    user_type = models.CharField('ユーザー種別', max_length=20, choices=USER_TYPE_CHOICES, default='internal')
    is_first_login = models.BooleanField('初回ログイン', default=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    class Meta:
        db_table = 'users'
        verbose_name = 'ユーザー'
        verbose_name_plural = 'ユーザー'
    
    def __str__(self):
        return self.email

