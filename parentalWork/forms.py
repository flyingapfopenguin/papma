from crispy_forms.bootstrap import FormActions
from crispy_forms.helper import FormHelper
from crispy_forms.layout import HTML, Div, Field, Layout, Submit
from django import forms

from .models import CorrectionHours, DifferentWorkingHours, WorkPerformed


class WorkPerformedForm(forms.ModelForm):
    class Meta:
        model = WorkPerformed
        fields = ["parent", "date", "description", "numberOfHours"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }
        labels = {
            "parent": "Parent",
            "date": "Date",
            "description": "Description",
            "numberOfHours": "Number of Hours",
        }
        help_texts = {
            "parent": "Leave empty if work was done by external person",
            "description": "Describe the work performed",
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        self.child = kwargs.pop("child", None)
        super().__init__(*args, **kwargs)

        # Filter parents to only show parents of this child
        if self.child:
            self.fields["parent"].queryset = self.child.parents.all()

        # If user is a parent (not manager), hide parent field and pre-select
        from .views import is_manager

        self.fields["parent"].label_from_instance = lambda obj: obj.get_full_name()
        if self.user and not is_manager(self.user):
            self.fields["parent"].widget = forms.HiddenInput()
            self.fields["parent"].initial = self.user

        self.helper = FormHelper()
        self.helper.form_method = "post"

        self.helper.layout = Layout(
            Field("date"),
            Field("description"),
            Field("numberOfHours", min=1),
            (
                Field("parent")
                if self.user and is_manager(self.user)
                else Field("parent", type="hidden")
            ),
            FormActions(
                HTML(
                    '<a href="{% url "parentalWork:parentHoursChild" child.pk %}" class="btn btn-outline-secondary">Cancel</a>'
                ),
                Submit("submit", "Save Work Entry", css_class="btn btn-primary"),
            ),
        )


class CorrectionHoursForm(forms.ModelForm):
    class Meta:
        model = CorrectionHours
        fields = ["date", "numberOfHours", "description"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }
        labels = {
            "date": "Settlement Date",
            "numberOfHours": "Number of Hours",
            "description": "Description",
        }
        help_texts = {
            "numberOfHours": "Can be negative for deductions, positive for credits",
            "description": "Explain the reason for this correction",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.helper = FormHelper()
        self.helper.form_method = "post"

        self.helper.layout = Layout(
            Field("date"),
            Field("numberOfHours"),
            Field("description"),
            FormActions(
                HTML(
                    '<a href="{% url "parentalWork:parentHoursChild" child.pk %}" class="btn btn-outline-secondary">Cancel</a>'
                ),
                Submit("submit", "Save Correction", css_class="btn btn-primary"),
            ),
        )


class DifferentWorkingHoursForm(forms.ModelForm):
    class Meta:
        model = DifferentWorkingHours
        fields = ["start", "end", "numberOfHours"]
        widgets = {
            "start": forms.DateInput(attrs={"type": "date"}),
            "end": forms.DateInput(attrs={"type": "date"}),
        }
        labels = {
            "start": "Start Date",
            "end": "End Date",
            "numberOfHours": "Hours per Month",
        }
        help_texts = {
            "numberOfHours": "Required hours per month during this period",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.helper = FormHelper()
        self.helper.form_method = "post"

        self.helper.layout = Layout(
            Div(
                Div("start", css_class="col-md-6"),
                Div("end", css_class="col-md-6"),
                css_class="row",
            ),
            Field("numberOfHours"),
            FormActions(
                HTML(
                    '<a href="{% url "parentalWork:parentHoursChild" child.pk %}" class="btn btn-outline-secondary">Cancel</a>'
                ),
                Submit("submit", "Save Different Hours", css_class="btn btn-primary"),
            ),
        )
