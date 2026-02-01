from django.contrib import admin

from .models import CorrectionHours, DifferentWorkingHours, WorkPerformed

# Register your models here.

admin.site.register(CorrectionHours)
admin.site.register(DifferentWorkingHours)
admin.site.register(WorkPerformed)
