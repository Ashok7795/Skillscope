from django.contrib import admin

from .models import DimCompany, DimLocation, FactJob


@admin.register(FactJob)
class FactJobAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "location", "posted_date", "salary_min_lpa",
                    "salary_max_lpa", "work_mode", "source")
    list_filter = ("work_mode", "source", "location")
    search_fields = ("title", "company__name", "description")
    date_hierarchy = "posted_date"
    list_select_related = ("company", "location")


admin.site.register(DimCompany)
admin.site.register(DimLocation)
