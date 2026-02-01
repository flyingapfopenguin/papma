# forms.py
from crispy_forms.bootstrap import FormActions
from crispy_forms.helper import FormHelper
from crispy_forms.layout import HTML, Div, Field, Layout, Submit
from django import forms

from .models import Child


class ChildForm(forms.ModelForm):
    class Meta:
        model = Child
        fields = [
            "name",
            "careStart",
            "careEnd",
            "parents",
            "requiredHoursPerMonth",
            "visible",
        ]
        widgets = {
            "careStart": forms.DateInput(attrs={"type": "date"}),
            "careEnd": forms.DateInput(attrs={"type": "date"}),
            "parents": forms.SelectMultiple(attrs={"size": "12"}),
        }
        labels = {
            "name": "Name",
            "careStart": "Care Start Date",
            "careEnd": "Care End Date",
            "parents": "Parents",
            "requiredHoursPerMonth": "Required Hours per Month",
            "visible": "Visible",
        }
        help_texts = {
            "parents": "Hold Ctrl (Cmd on Mac) to select multiple parents",
            "requiredHoursPerMonth": "Number of hours this child's parents must contribute per month (default: 3)",
            "visible": "Invisible children are stored in the archive",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_class = "needs-validation"
        self.helper.attrs = {"novalidate": ""}
        self.fields["parents"].label_from_instance = lambda obj: obj.get_full_name()

        # Define layout
        self.helper.layout = Layout(
            Field("name", placeholder="Child's name", css_class="form-control-lg"),
            Div(
                Div("careStart", css_class="col-md-6"),
                Div("careEnd", css_class="col-md-6"),
                css_class="row",
            ),
            Field("parents"),
            Field("requiredHoursPerMonth", min=0, css_class="form-control"),
            Div(
                Field("visible", template="management/crispyCheckbox.html"),
                css_class="mb-4",
            ),
            FormActions(
                HTML(
                    '<a href="{% url "management:childrenList" %}" class="btn btn-outline-secondary">Cancel</a>'
                ),
                Submit("submit", self.get_submit_text(), css_class="btn btn-primary"),
            ),
        )

    def get_submit_text(self):
        if self.instance.pk:
            return "Save Changes"
        return "Add Child"
