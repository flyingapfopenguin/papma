from datetime import date

from dateutil.relativedelta import relativedelta
from django.contrib.auth.models import User
from django.db import models
from django.db.models import Sum

from management.models import Child


class CorrectionHours(models.Model):
    child = models.ForeignKey(
        Child,
        verbose_name="child",
        on_delete=models.CASCADE,
    )
    date = models.DateField(
        "settlement date",
    )
    numberOfHours = models.IntegerField(
        "number of hours",
    )
    description = models.CharField(
        "description",
        max_length=256,
    )

    class Meta:
        verbose_name = "correction hours"
        verbose_name_plural = "correction hours"
        ordering = ["-date"]

    def __str__(self):
        return f"correction hours for {self.child}"


class DifferentWorkingHours(models.Model):
    child = models.ForeignKey(
        Child,
        verbose_name="child",
        on_delete=models.CASCADE,
    )
    start = models.DateField(
        "start",
    )
    end = models.DateField(
        "end",
    )
    numberOfHours = models.IntegerField(
        "number of hours per month",
    )

    def get_start(self):
        return self.start.strftime("%B %Y")

    def get_end(self):
        return self.end.strftime("%B %Y")

    class Meta:
        verbose_name = "different working hours"
        verbose_name_plural = "different working hours"
        ordering = ["-start"]

    def __str__(self):
        return f"different working hours for {self.child} from {self.get_start()} till {self.get_end()}"


class WorkPerformed(models.Model):
    parent = models.ForeignKey(
        User,
        verbose_name="parent",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    child = models.ForeignKey(
        Child,
        verbose_name="child",
        on_delete=models.CASCADE,
    )
    date = models.DateField(
        "date",
    )
    description = models.CharField(
        "description",
        max_length=256,
    )
    numberOfHours = models.IntegerField(
        "number of hours",
    )
    draft = models.BooleanField(
        "draft",
        default=False,
    )
    createdAt = models.DateTimeField(
        auto_now_add=True,
    )
    approvedBy = models.ForeignKey(
        User,
        verbose_name="approved by",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="approved_work",
    )
    approvedAt = models.DateTimeField(
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = "performed work"
        verbose_name_plural = "performed work"
        ordering = ["-date", "-createdAt"]

    def __str__(self):
        return f"{self.description} ({self.numberOfHours} hours)"


# Helper methods for calculations
class ParentHoursCalculator:
    @staticmethod
    def get_required_hours_for_child(child, target_date=None):
        """Calculate required hours for a child up to target_date"""
        if target_date is None:
            target_date = date.today()

        # Base hours from child's requiredHoursPerMonth field
        base_hours_per_month = child.requiredHoursPerMonth
        total_required = 0

        # Calculate months between careStart and target_date
        start_date = max(
            child.careStart, date(child.careStart.year, child.careStart.month, 1)
        )
        end_date = min(target_date, child.careEnd)

        current_date = start_date
        while current_date <= end_date:
            # Check for different working hours in this period
            different_hours = DifferentWorkingHours.objects.filter(
                child=child, start__lte=current_date, end__gte=current_date
            ).first()

            hours_this_month = (
                different_hours.numberOfHours
                if different_hours
                else base_hours_per_month
            )
            total_required += hours_this_month

            # Move to next month
            current_date = current_date + relativedelta(months=1)
            current_date = current_date.replace(day=1)  # First day of month

        return total_required

    @staticmethod
    def get_performed_hours_for_child(child, include_drafts=False):
        """Get total performed hours for a child"""
        queryset = WorkPerformed.objects.filter(child=child)
        if not include_drafts:
            queryset = queryset.filter(draft=False)

        return queryset.aggregate(total=Sum("numberOfHours"))["total"] or 0

    @staticmethod
    def get_correction_hours_for_child(child):
        """Get total correction hours for a child"""
        return (
            CorrectionHours.objects.filter(child=child).aggregate(
                total=Sum("numberOfHours")
            )["total"]
            or 0
        )

    @staticmethod
    def get_balance_for_child(child, include_drafts=False):
        """Calculate current balance for a child"""
        required = ParentHoursCalculator.get_required_hours_for_child(child)
        performed = ParentHoursCalculator.get_performed_hours_for_child(
            child, include_drafts
        )
        corrections = ParentHoursCalculator.get_correction_hours_for_child(child)

        return performed + corrections - required
