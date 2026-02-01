from django.contrib.auth.models import User
from django.db import models


class Child(models.Model):
    name = models.CharField(
        "name",
        max_length=1024,
    )
    careStart = models.DateField(
        "start of contract",
    )
    careEnd = models.DateField(
        "end of contract",
    )
    parents = models.ManyToManyField(
        User,
        verbose_name="parents",
    )
    visible = models.BooleanField(
        "visible",
        default=True,
    )
    requiredHoursPerMonth = models.IntegerField(
        "required hours per month",
        default=3,
        help_text="Number of hours required per month for this child",
    )

    def get_care_start(self):
        return self.careStart.strftime("%B %Y")

    def get_care_end(self):
        return self.careEnd.strftime("%B %Y")

    class Meta:
        verbose_name = "child"
        verbose_name_plural = "children"

    def __str__(self):
        return str(self.name)
