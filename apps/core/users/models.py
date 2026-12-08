from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    patronymic = models.CharField("Отчество", max_length=150, blank=True)
    phone = models.CharField("Номер телефона", max_length=32, blank=True)
    telegram = models.CharField("Telegram", max_length=64, blank=True)
    workplace = models.CharField("Место работы", max_length=250, blank=True)
    job_title = models.CharField("Должность", max_length=150, blank=True)
    specialty = models.CharField("Специальность", max_length=150, blank=True)
    country = models.CharField("Страна", max_length=100, blank=True)
    region = models.CharField("Субъект РФ", max_length=150, blank=True)
    city = models.CharField("Город", max_length=150, blank=True)
    gender = models.CharField("Пол", max_length=16, blank=True, choices=[["male","Мужской"],["female","Женский"]])
    academic_degree = models.CharField("Учёная степень", max_length=32, blank=True, choices=[["none","Нет"],["candidate","Кандидат наук"],["doctor","Доктор наук"],["other","Другая"]])
