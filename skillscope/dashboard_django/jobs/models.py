"""Unmanaged models: the warehouse schema is owned by db/schema.sql; Django reads/curates it."""
from django.db import models


class DimCompany(models.Model):
    company_id = models.AutoField(primary_key=True)
    name = models.TextField(unique=True)
    industry = models.TextField(null=True)
    size_band = models.TextField(null=True)

    class Meta:
        managed = False
        db_table = "dim_company"

    def __str__(self):
        return self.name


class DimLocation(models.Model):
    location_id = models.AutoField(primary_key=True)
    city = models.TextField(unique=True)
    state = models.TextField(null=True)

    class Meta:
        managed = False
        db_table = "dim_location"

    def __str__(self):
        return self.city


class FactJob(models.Model):
    job_id = models.AutoField(primary_key=True)
    title = models.TextField()
    company = models.ForeignKey(DimCompany, models.DO_NOTHING, db_column="company_id")
    location = models.ForeignKey(DimLocation, models.DO_NOTHING, db_column="location_id")
    posted_date = models.DateField()
    experience_min = models.IntegerField()
    experience_max = models.IntegerField(null=True)
    salary_min_lpa = models.DecimalField(max_digits=5, decimal_places=2, null=True)
    salary_max_lpa = models.DecimalField(max_digits=5, decimal_places=2, null=True)
    work_mode = models.TextField(null=True)
    source = models.TextField(null=True)
    description = models.TextField(null=True)

    class Meta:
        managed = False
        db_table = "fact_job"
        ordering = ["-posted_date"]

    def __str__(self):
        return f"{self.title} @ {self.company}"
